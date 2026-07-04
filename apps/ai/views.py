from django.utils import timezone
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.accounts.permissions import IsDoctor, IsPatient
from .models import DiagnosisSuggestion, ImageAnalysis, ChronicAlert, TriageSession
from .serializers import DiagnosisSerializer, ImageAnalysisSerializer, ChronicAlertSerializer, TriageSessionSerializer

class DiagnosisSuggestionViewSet(viewsets.ModelViewSet):
    serializer_class = DiagnosisSerializer
    permission_classes = [IsDoctor]
    def get_queryset(self):
        return DiagnosisSuggestion.objects.filter(
            consultation__reservation__doctor=self.request.user.doctor_profile
        ).order_by("-created_at")

class ChronicAlertViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ChronicAlertSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.primary_role == "medecin":
            return ChronicAlert.objects.filter(
                patient__reservations__doctor=user.doctor_profile
            ).distinct().order_by("-triggered_at")
        if user.primary_role == "patient":
            return user.patient_profile.chronic_alerts.all().order_by("-triggered_at")
        return ChronicAlert.objects.none()

    @action(detail=True, methods=["post"], url_path="acknowledge")
    def acknowledge(self, request, pk=None):
        if request.user.primary_role != "medecin":
            return Response({"detail": "Réservé au médecin."}, status=403)
        alert = self.get_object()
        alert.acknowledged = True
        alert.acknowledged_by = request.user.doctor_profile
        alert.acknowledged_at = timezone.now()
        alert.save()
        return Response(ChronicAlertSerializer(alert).data)

class TriageSessionViewSet(viewsets.ModelViewSet):
    serializer_class = TriageSessionSerializer
    permission_classes = [IsPatient]

    def get_queryset(self):
        return self.request.user.patient_profile.triage_sessions.all().order_by("-started_at")

    def perform_create(self, serializer):
        serializer.save(patient=self.request.user.patient_profile)

    @action(detail=True, methods=["post"], url_path="message")
    def add_message(self, request, pk=None):
        session = self.get_object()
        msg = {"role": "user", "content": request.data.get("content","")}
        session.conversation = (session.conversation or []) + [msg]
        # Placeholder : en prod, appel LLM ici
        ai_reply = {"role": "assistant", "content": "[Réponse IA à brancher]"}
        session.conversation.append(ai_reply)
        session.save()
        return Response(TriageSessionSerializer(session).data)

    @action(detail=True, methods=["post"], url_path="close")
    def close_session(self, request, pk=None):
        session = self.get_object()
        session.triage_outcome = request.data.get("outcome")
        session.summary = request.data.get("summary","")
        session.ended_at = timezone.now()
        session.save()
        return Response(TriageSessionSerializer(session).data)