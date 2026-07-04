from django.db import models
from apps.patients.models import Patient, Accountant
from apps.consultations.models import Consultation


class Transaction(models.Model):
    OP_TYPES = [("payment","Paiement"),("refund","Remboursement"),
                ("subscription","Abonnement"),("b2b","Partenariat")]
    STATUS = [("pending","En attente"),("completed","Terminé"),
              ("failed","Échoué"),("refunded","Remboursé")]
    METHODS = [("MOBILE_MONEY","Mobile Money"),("CASH","Espèces"),
               ("CARD","Carte bancaire"),("INSURANCE","Assurance")]
    accountant = models.ForeignKey(Accountant, on_delete=models.SET_NULL,
                                    null=True, blank=True, related_name="transactions")
    patient = models.ForeignKey(Patient, on_delete=models.SET_NULL,
                                 null=True, blank=True, related_name="transactions")
    consultation = models.ForeignKey(Consultation, on_delete=models.SET_NULL,
                                      null=True, blank=True, related_name="transactions")
    operation_type = models.CharField(max_length=20, choices=OP_TYPES)
    method = models.CharField(max_length=50, choices=METHODS, default="MOBILE_MONEY")
    fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    transaction_amount = models.DecimalField(max_digits=10, decimal_places=2)
    initial_amount = models.DecimalField(max_digits=10, decimal_places=2)
    final_amount = models.DecimalField(max_digits=10, decimal_places=2)
    reason = models.TextField()
    status = models.CharField(max_length=15, choices=STATUS, default="pending")
    date_time = models.DateTimeField(auto_now_add=True)
    class Meta:
        db_table = "payment_transaction"
        indexes = [models.Index(fields=["patient","date_time"], name="idx_transaction_patient")]
    def __str__(self): return f"Transaction #{self.id} — {self.get_status_display()}"