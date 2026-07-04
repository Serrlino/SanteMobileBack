from rest_framework import viewsets, generics, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.accounts.permissions import IsDoctor, IsPatient, IsDoctorOrAdmin, IsAdminOrSuperAdmin
from .models import Patient, Doctor, Specialty, MedicalRecord, HealthData, Drug, Treatment, Warning
from .serializers import (
    PatientSerializer, DoctorSerializer, SpecialtySerializer,
    MedicalRecordSerializer, HealthDataSerializer, DrugSerializer,
    TreatmentSerializer, WarningSerializer
)


class SpecialtyViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Specialty.objects.all().order_by("label")
    serializer_class = SpecialtySerializer
    permission_classes = [permissions.IsAuthenticated]


class PatientViewSet(viewsets.ReadOnlyModelViewSet):
    """Médecins et admins peuvent lister/voir les patients de leur workspace."""
    serializer_class = PatientSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.primary_role == "patient":
            return Patient.objects.filter(user=user)
        if user.primary_role == "medecin":
            # Patients ayant eu une réservation avec ce médecin
            return Patient.objects.filter(
                reservations__doctor=user.doctor_profile
            ).distinct()
        if user.primary_role in ("admin","superadmin"):
            return Patient.objects.all()
        return Patient.objects.none()

    @action(detail=True, methods=["get"], url_path="medical-record")
    def medical_record(self, request, pk=None):
        patient = self.get_object()
        record = getattr(patient, "medical_record", None)
        if not record:
            return Response({"detail": "Aucun dossier médical."}, status=404)
        return Response(MedicalRecordSerializer(record).data)

    @action(detail=True, methods=["get","post"], url_path="health-data")
    def health_data(self, request, pk=None):
        patient = self.get_object()
        if request.method == "GET":
            qs = patient.health_data.all().order_by("-date_time")
            t = request.query_params.get("type")
            if t: qs = qs.filter(type=t)
            return Response(HealthDataSerializer(qs, many=True).data)
        s = HealthDataSerializer(data=request.data, context={"request": request})
        s.is_valid(raise_exception=True)
        s.save(patient=patient)
        return Response(s.data, status=201)

    @action(detail=True, methods=["get"], url_path="treatments")
    def treatments(self, request, pk=None):
        patient = self.get_object()
        qs = patient.treatments.filter(active=True).select_related("drug")
        return Response(TreatmentSerializer(qs, many=True).data)

    @action(detail=True, methods=["get"], url_path="warnings")
    def warnings(self, request, pk=None):
        patient = self.get_object()
        return Response(WarningSerializer(patient.warnings.all().order_by("-created_at"), many=True).data)


class MyHealthDataViewSet(viewsets.ModelViewSet):
    """Patient accède à ses propres constantes vitales."""
    serializer_class = HealthDataSerializer
    permission_classes = [IsPatient]

    def get_queryset(self):
        return self.request.user.patient_profile.health_data.all().order_by("-date_time")

    def perform_create(self, serializer):
        serializer.save(patient=self.request.user.patient_profile)


class DoctorViewSet(viewsets.ReadOnlyModelViewSet):
    """Liste des médecins — filtrables par workspace et spécialité."""
    queryset = Doctor.objects.select_related("user","workspace").prefetch_related("specialties").all()
    serializer_class = DoctorSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["workspace","specialties"]
    search_fields = ["user__first_name","user__last_name","mat"]

    @action(detail=True, methods=["get"], url_path="schedule")
    def schedule(self, request, pk=None):
        from apps.consultations.models import Reservation
        from apps.consultations.serializers import ReservationSerializer
        doctor = self.get_object()
        upcoming = Reservation.objects.filter(
            doctor=doctor, status__in=["pending","confirmed"]
        ).order_by("consultation_date","consultation_start_time")
        return Response(ReservationSerializer(upcoming, many=True).data)


class DrugViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Drug.objects.all().order_by("name")
    serializer_class = DrugSerializer
    permission_classes = [permissions.IsAuthenticated]
    search_fields = ["name","format"]


class TreatmentViewSet(viewsets.ModelViewSet):
    """Gestion des traitements — médecin écrit, patient lit."""
    serializer_class = TreatmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.primary_role == "patient":
            return user.patient_profile.treatments.select_related("drug").filter(active=True)
        if user.primary_role == "medecin":
            return Treatment.objects.filter(
                patient__reservations__doctor=user.doctor_profile
            ).select_related("drug","patient").distinct()
        return Treatment.objects.none()

    def get_permissions(self):
        if self.action in ("create","update","partial_update","destroy"):
            return [IsDoctor()]
        return [permissions.IsAuthenticated()]