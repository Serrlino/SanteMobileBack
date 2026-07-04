from django.db import models
from apps.patients.models import Patient


class SubscriptionPlan(models.Model):
    name = models.CharField(max_length=50)
    description = models.TextField(blank=True, default="")
    price_cfa = models.DecimalField(max_digits=10, decimal_places=2)
    duration_days = models.IntegerField()
    class Meta:
        db_table = "subscription_plan"
    def __str__(self): return self.name


class PatientSubscription(models.Model):
    STATUS = [("ACTIVE","Actif"),("EXPIRED","Expiré"),("CANCELLED","Annulé")]
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="subscriptions")
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.RESTRICT, related_name="subscriptions")
    start_date = models.DateField(auto_now_add=True)
    end_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS, default="ACTIVE")
    class Meta:
        db_table = "patient_subscription"
