from django.db import models


class Pharmacy(models.Model):
    name = models.CharField(max_length=150)
    address = models.TextField(blank=True, default="")
    latitude = models.FloatField()
    longitude = models.FloatField()
    phone = models.CharField(max_length=20, blank=True, default="")
    is_open_24h = models.BooleanField(default=False)
    district = models.CharField(max_length=100, blank=True, default="")
    class Meta:
        db_table = "pharmacy"
        indexes = [models.Index(fields=["latitude","longitude"], name="idx_pharmacy_location")]
    def __str__(self): return self.name
