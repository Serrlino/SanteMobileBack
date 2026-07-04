from django.contrib import admin
from .models import Pharmacy
@admin.register(Pharmacy)
class PharmacyAdmin(admin.ModelAdmin):
    list_display = ["name","district","phone","is_open_24h"]
    list_filter = ["district","is_open_24h"]
    search_fields = ["name","address"]