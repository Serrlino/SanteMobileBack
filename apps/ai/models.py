from django.db import models
from apps.patients.models import Patient, Doctor, Specialty
from apps.consultations.models import Consultation


class DiagnosisSuggestion(models.Model):
    consultation = models.ForeignKey(Consultation, on_delete=models.CASCADE,
                                      related_name="ai_suggestions")
    symptoms_input = models.JSONField()
    differential_diagnosis = models.JSONField()
    confidence = models.DecimalField(max_digits=4, decimal_places=3, default=0)
    model_version = models.CharField(max_length=30, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        db_table = "ai_diagnosis_suggestion"


class ImageAnalysis(models.Model):
    document = models.ForeignKey("patients.Document", on_delete=models.CASCADE,
                                  related_name="ai_analyses")
    model_used = models.CharField(max_length=50)
    findings = models.JSONField()
    confidence = models.DecimalField(max_digits=4, decimal_places=3, default=0)
    analyzed_at = models.DateTimeField(auto_now_add=True)
    reviewed_by = models.ForeignKey(Doctor, on_delete=models.SET_NULL,
                                     null=True, blank=True, related_name="image_reviews")
    class Meta:
        db_table = "ai_image_analysis"


class ChronicAlert(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="chronic_alerts")
    alert_type = models.CharField(max_length=50)
    risk_score = models.DecimalField(max_digits=4, decimal_places=3)
    context_data = models.JSONField(default=dict)
    triggered_at = models.DateTimeField(auto_now_add=True)
    acknowledged = models.BooleanField(default=False)
    acknowledged_by = models.ForeignKey(Doctor, on_delete=models.SET_NULL,
                                         null=True, blank=True, related_name="acknowledged_alerts")
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    class Meta:
        db_table = "ai_chronic_alert"
        indexes = [models.Index(fields=["patient","acknowledged"], name="idx_chronic_alert_patient")]


class TriageSession(models.Model):
    OUTCOMES = [("self_care","Automédication"),("teleconsult","Téléconsultation"),
                ("emergency","Urgence")]
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="triage_sessions")
    conversation = models.JSONField(default=list)
    triage_outcome = models.CharField(max_length=20, choices=OUTCOMES, null=True, blank=True)
    summary = models.TextField(blank=True, default="")
    recommended_specialty = models.ForeignKey(Specialty, on_delete=models.SET_NULL,
                                               null=True, blank=True)
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    class Meta:
        db_table = "ai_triage_session"