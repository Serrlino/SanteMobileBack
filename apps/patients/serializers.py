from rest_framework import serializers
from apps.accounts.serializers import UserPublicSerializer
from .models import (
    Patient, Doctor, Accountant, Specialty, MedicalRecord,
    Document, HealthData, Drug, Treatment, Warning
)


class SpecialtySerializer(serializers.ModelSerializer):
    class Meta:
        model = Specialty
        fields = ["id","label","description"]


class PatientSerializer(serializers.ModelSerializer):
    user = UserPublicSerializer(read_only=True)
    has_subscription = serializers.SerializerMethodField()
    class Meta:
        model = Patient
        fields = ["id","user","blood_type","rhesus","height","weight","district","has_subscription"]
    def get_has_subscription(self, obj):
        return obj.subscriptions.filter(status="ACTIVE").exists()


class DoctorSerializer(serializers.ModelSerializer):
    user = UserPublicSerializer(read_only=True)
    specialties = SpecialtySerializer(many=True, read_only=True)
    workspace_name = serializers.CharField(source="workspace.name", read_only=True)
    class Meta:
        model = Doctor
        fields = ["id","user","workspace_name","mat","tarif","specialties"]


class AccountantSerializer(serializers.ModelSerializer):
    user = UserPublicSerializer(read_only=True)
    class Meta:
        model = Accountant
        fields = ["id","user"]


class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = ["id","doc_type","file_path","file_hash","uploaded_at","ocr_text","uploaded_by"]
        read_only_fields = ["id","uploaded_at","file_hash","ocr_text"]


class MedicalRecordSerializer(serializers.ModelSerializer):
    documents = DocumentSerializer(many=True, read_only=True)
    class Meta:
        model = MedicalRecord
        fields = ["id","created_at","documents"]


class HealthDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = HealthData
        fields = ["id","type","value","date_time","source"]
        read_only_fields = ["id","date_time"]

    def create(self, validated_data):
        return HealthData.objects.create(**validated_data)


class DrugSerializer(serializers.ModelSerializer):
    class Meta:
        model = Drug
        fields = ["id","name","description","format","capacity"]


class TreatmentSerializer(serializers.ModelSerializer):
    drug = DrugSerializer(read_only=True)
    drug_id = serializers.PrimaryKeyRelatedField(
        queryset=Drug.objects.all(), source="drug", write_only=True
    )
    class Meta:
        model = Treatment
        fields = ["id","drug","drug_id","consultation","dose","frequency",
                  "start_date","end_date","active"]
        read_only_fields = ["id"]


class WarningSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warning
        fields = ["id","source","reason","action","created_at"]
        read_only_fields = ["id","created_at"]