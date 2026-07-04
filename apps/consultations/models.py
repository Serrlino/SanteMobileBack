from django.db import models
from apps.accounts.models import User
from apps.patients.models import Patient, Doctor


class Reservation(models.Model):
    TYPE = [("video","Vidéo"),("chat","Chat"),("in_person","Présentiel")]
    STATUS = [("pending","En attente"),("confirmed","Confirmé"),
              ("cancelled","Annulé"),("completed","Terminé")]
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="reservations")
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name="reservations")
    date_time = models.DateTimeField(auto_now_add=True)
    consultation_date = models.DateField()
    consultation_start_time = models.TimeField()
    consultation_end_time = models.TimeField()
    consult_type = models.CharField(max_length=15, choices=TYPE, default="video")
    status = models.CharField(max_length=15, choices=STATUS, default="pending")
    class Meta:
        db_table = "consultation_reservation"
    def __str__(self):
        return f"{self.patient} → Dr.{self.doctor} le {self.consultation_date}"


class Consultation(models.Model):
    STATUS = [("waiting","En attente"),("ongoing","En cours"),
              ("completed","Terminée"),("abandoned","Abandonnée")]
    reservation = models.OneToOneField(Reservation, on_delete=models.CASCADE,
                                        related_name="consultation")
    webrtc_room_url = models.TextField(blank=True, default="")
    status = models.CharField(max_length=15, choices=STATUS, default="waiting")
    start_time = models.DateTimeField(null=True, blank=True)
    end_time = models.DateTimeField(null=True, blank=True)
    diagnostic = models.TextField(blank=True, default="")
    class Meta:
        db_table = "consultation_consultation"
    def __str__(self):
        return f"Consultation #{self.id} — {self.status}"


class Message(models.Model):
    consultation = models.ForeignKey(Consultation, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sent_messages")
    content = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        db_table = "consultation_message"
        indexes = [models.Index(fields=["consultation","sent_at"], name="idx_message_consultation")]
    def __str__(self): return f"Msg #{self.id} de {self.sender} à {self.sent_at}"