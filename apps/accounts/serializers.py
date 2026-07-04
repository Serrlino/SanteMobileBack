from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import User, Workspace, Admin, SuperAdmin


class WorkspaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Workspace
        fields = ["id","name","slug","description","logo_path","city","country","status","created_at","updated_at"]
        read_only_fields = ["id","created_at","updated_at"]


class UserPublicSerializer(serializers.ModelSerializer):
    role = serializers.CharField(source="primary_role", read_only=True)
    full_name = serializers.SerializerMethodField()
    class Meta:
        model = User
        fields = ["id","username","email","first_name","last_name","full_name","gender","birthdate","role"]
    def get_full_name(self, obj): return obj.get_full_name() or obj.username


class MeSerializer(UserPublicSerializer):
    workspace = serializers.SerializerMethodField()
    profile = serializers.SerializerMethodField()
    class Meta(UserPublicSerializer.Meta):
        fields = UserPublicSerializer.Meta.fields + ["workspace","profile"]

    def get_workspace(self, obj):
        ws = None
        r = obj.primary_role
        if r == "admin" and hasattr(obj,"admin_profile"): ws = obj.admin_profile.workspace
        elif r == "medecin" and hasattr(obj,"doctor_profile"): ws = obj.doctor_profile.workspace
        elif r == "comptable" and hasattr(obj,"accountant_profile"): ws = obj.accountant_profile.workspace
        return WorkspaceSerializer(ws).data if ws else None

    def get_profile(self, obj):
        r = obj.primary_role
        if r == "patient":
            from apps.patients.serializers import PatientSerializer
            return PatientSerializer(obj.patient_profile).data
        if r == "medecin":
            from apps.patients.serializers import DoctorSerializer
            return DoctorSerializer(obj.doctor_profile).data
        if r == "comptable": return {"id": obj.accountant_profile.id}
        if r == "admin": return {"id": obj.admin_profile.id, "status": obj.admin_profile.status}
        if r == "superadmin": return {"id": obj.superadmin_profile.id, "level": obj.superadmin_profile.level}
        return None


class CustomTokenSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["role"] = user.primary_role
        token["username"] = user.username
        token["full_name"] = user.get_full_name() or user.username
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data["user"] = MeSerializer(self.user).data
        return data


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    district = serializers.CharField(write_only=True, required=False, allow_blank=True, default="")
    class Meta:
        model = User
        fields = ["id","username","email","password","first_name","last_name","gender","birthdate","district"]

    def validate_email(self, v):
        if User.objects.filter(email=v).exists(): raise serializers.ValidationError("E-mail déjà utilisé.")
        return v

    def create(self, validated_data):
        from apps.patients.models import Patient, MedicalRecord
        district = validated_data.pop("district","")
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        patient = Patient.objects.create(user=user, district=district)
        MedicalRecord.objects.create(patient=patient)
        return user


class CreateUserSerializer(serializers.ModelSerializer):
    """Création d'un professionnel (médecin/comptable/admin) par l'admin du workspace."""
    password = serializers.CharField(write_only=True, validators=[validate_password])
    role = serializers.ChoiceField(choices=["medecin","comptable","admin"], write_only=True)
    workspace_id = serializers.IntegerField(write_only=True, required=False)
    specialties = serializers.ListField(child=serializers.IntegerField(), write_only=True, required=False)
    tarif = serializers.DecimalField(max_digits=10, decimal_places=2, write_only=True, required=False, default=5000)
    mat = serializers.CharField(write_only=True, required=False, allow_blank=True, default="")

    class Meta:
        model = User
        fields = ["id","username","email","password","first_name","last_name","gender","birthdate",
                  "role","workspace_id","specialties","tarif","mat"]

    def validate_email(self, v):
        if User.objects.filter(email=v).exists(): raise serializers.ValidationError("E-mail déjà utilisé.")
        return v

    def create(self, validated_data):
        from apps.patients.models import Doctor, Accountant, Specialty
        role = validated_data.pop("role")
        workspace_id = validated_data.pop("workspace_id", None)
        specialties = validated_data.pop("specialties", [])
        tarif = validated_data.pop("tarif", 5000)
        mat = validated_data.pop("mat", "")
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        if role == "medecin" and workspace_id:
            doc = Doctor.objects.create(user=user, workspace_id=workspace_id, tarif=tarif, mat=mat or None)
            if specialties:
                doc.specialties.set(Specialty.objects.filter(id__in=specialties))
        elif role == "comptable" and workspace_id:
            Accountant.objects.create(user=user, workspace_id=workspace_id)
        elif role == "admin" and workspace_id:
            Admin.objects.create(user=user, workspace_id=workspace_id)
        return user