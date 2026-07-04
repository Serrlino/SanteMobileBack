import uuid
from django.utils import timezone
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.accounts.permissions import IsDoctor, IsPatient, IsAdminOrSuperAdmin
from apps.patients.models import Patient
from .models import Reservation, Consultation, Message
from .serializers import (
    ReservationSerializer, ConsultationSerializer,
    ConsultationListSerializer, MessageSerializer
)


class ReservationViewSet(viewsets.ModelViewSet):
    serializer_class = ReservationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = Reservation.objects.select_related(
            "patient__user","doctor__user","doctor__workspace"
        ).all()
        if user.primary_role == "patient":
            return qs.filter(patient=user.patient_profile).order_by("-consultation_date")
        if user.primary_role == "medecin":
            return qs.filter(doctor=user.doctor_profile).order_by("consultation_date","consultation_start_time")
        if user.primary_role in ("admin","superadmin"):
            return qs.order_by("-consultation_date")
        return qs.none()

    def perform_create(self, serializer):
        if self.request.user.primary_role == "patient":
            serializer.save(patient=self.request.user.patient_profile)
        else:
            serializer.save()

    def perform_update(self, serializer):
        instance = serializer.save()
        # Création automatique de la session de consultation à la confirmation
        if instance.status == "confirmed" and not hasattr(instance, "consultation"):
            room = f"sm-{uuid.uuid4().hex[:12]}"
            Consultation.objects.create(
                reservation=instance,
                webrtc_room_url=f"https://meet.jit.si/{room}",
            )

    @action(detail=False, methods=["get"], url_path="available-slots")
    def available_slots(self, request):
        """GET /api/reservations/available-slots/?doctor=<id>&date=<YYYY-MM-DD>"""
        doctor_id = request.query_params.get("doctor")
        date = request.query_params.get("date")
        if not doctor_id or not date:
            return Response({"detail": "Paramètres doctor et date requis."}, status=400)
        booked = Reservation.objects.filter(
            doctor_id=doctor_id, consultation_date=date,
            status__in=["pending","confirmed"]
        ).values_list("consultation_start_time", flat=True)
        return Response({"booked": list(booked)})


class ConsultationViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.action == "list": return ConsultationListSerializer
        return ConsultationSerializer

    def get_queryset(self):
        user = self.request.user
        qs = Consultation.objects.select_related(
            "reservation__patient__user","reservation__doctor__user"
        ).prefetch_related("messages__sender")
        if user.primary_role == "patient":
            return qs.filter(reservation__patient=user.patient_profile).order_by("-reservation__consultation_date")
        if user.primary_role == "medecin":
            return qs.filter(reservation__doctor=user.doctor_profile).order_by("reservation__consultation_date")
        if user.primary_role in ("admin","superadmin","comptable"):
            return qs.order_by("-reservation__consultation_date")
        return qs.none()

    @action(detail=True, methods=["post"], url_path="start")
    def start(self, request, pk=None):
        c = self.get_object()
        if request.user.primary_role != "medecin":
            return Response({"detail": "Réservé au médecin."}, status=403)
        c.status = "ongoing"
        c.start_time = timezone.now()
        c.save()
        return Response(ConsultationSerializer(c).data)

    @action(detail=True, methods=["post"], url_path="close")
    def close(self, request, pk=None):
        c = self.get_object()
        if request.user.primary_role != "medecin":
            return Response({"detail": "Réservé au médecin."}, status=403)
        diagnostic = request.data.get("diagnostic","")
        c.status = "completed"
        c.end_time = timezone.now()
        c.diagnostic = diagnostic
        c.save()
        c.reservation.status = "completed"
        c.reservation.save()
        return Response(ConsultationSerializer(c).data)

    @action(detail=True, methods=["get","post"], url_path="messages")
    def messages(self, request, pk=None):
        c = self.get_object()
        if request.method == "GET":
            return Response(MessageSerializer(c.messages.all().order_by("sent_at"), many=True).data)
        s = MessageSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        s.save(consultation=c, sender=request.user)
        return Response(s.data, status=201)