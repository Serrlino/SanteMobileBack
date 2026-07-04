from django.db import models
from apps.patients.models import Patient, Treatment


class Reminder(models.Model):
    CHANNELS = [("sms","SMS"),("push","Push"),("email","Email")]
    STATUS = [("pending","En attente"),("sent","Envoyé"),("failed","Échoué"),("cancelled","Annulé")]
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="reminders")
    treatment = models.ForeignKey(Treatment, on_delete=models.SET_NULL,
                                   null=True, blank=True, related_name="reminders")
    channel = models.CharField(max_length=10, choices=CHANNELS, default="sms")
    scheduled_at = models.DateTimeField()
    status = models.CharField(max_length=15, choices=STATUS, default="pending")
    sent_at = models.DateTimeField(null=True, blank=True)
    class Meta:
        db_table = "notification_reminder"
        indexes = [models.Index(fields=["scheduled_at","status"], name="idx_reminder_scheduled")]
