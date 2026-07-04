from rest_framework import serializers
from apps.accounts.serializers import UserPublicSerializer
from apps.patients.serializers import PatientSerializer, DoctorSerializer
from .models import Reservation, Consultation, Message

class ConsultationSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Consultation
        fields = ["id", "status", "webrtc_room_url", "diagnostic"]


class ReservationSerializer(serializers.ModelSerializer):
    patient_detail = PatientSerializer(source="patient", read_only=True)
    doctor_detail = DoctorSerializer(source="doctor", read_only=True)
    consultation = ConsultationSummarySerializer(read_only=True)  # ← ajout

    class Meta:
        model = Reservation
        fields = ["id","patient","patient_detail","doctor","doctor_detail",
                  "date_time","consultation_date","consultation_start_time",
                  "consultation_end_time","consult_type","status", "consultation"]
        read_only_fields = ["id","date_time"]

        extra_kwargs = {
            "patient": {"required": False}   # ← injecté par perform_create
        }

    def validate(self, data):
        if data.get("consultation_start_time") and data.get("consultation_end_time"):
            if data["consultation_start_time"] >= data["consultation_end_time"]:
                raise serializers.ValidationError("L'heure de fin doit être après l'heure de début.")
        return data


class MessageSerializer(serializers.ModelSerializer):
    sender = UserPublicSerializer(read_only=True)
    class Meta:
        model = Message
        fields = ["id","sender","content","sent_at"]
        read_only_fields = ["id","sender","sent_at"]


class ConsultationSerializer(serializers.ModelSerializer):
    reservation = ReservationSerializer(read_only=True)
    messages = MessageSerializer(many=True, read_only=True)
    class Meta:
        model = Consultation
        fields = ["id","reservation","webrtc_room_url","status","start_time","end_time","diagnostic","messages"]
        read_only_fields = ["id","reservation","webrtc_room_url"]

class ConsultationListSerializer(serializers.ModelSerializer):
    """Version légère pour les listes (sans messages ni réservation complète)."""
    patient_name = serializers.CharField(source="reservation.patient.user.get_full_name", read_only=True)
    doctor_name = serializers.CharField(source="reservation.doctor.user.get_full_name", read_only=True)
    consultation_date = serializers.DateField(source="reservation.consultation_date", read_only=True)
    start_time_slot = serializers.TimeField(source="reservation.consultation_start_time", read_only=True)
    patient_id = serializers.IntegerField(source="reservation.patient_id", read_only=True)
    doctor_id = serializers.IntegerField(source="reservation.doctor_id", read_only=True)
    class Meta:
        model = Consultation
        fields = ["id","patient_name","doctor_name","patient_id","doctor_id",
                  "consultation_date","start_time_slot","status","diagnostic", "webrtc_room_url"]