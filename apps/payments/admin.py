from django.contrib import admin
from .models import Transaction
@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ["id","patient","operation_type","method","final_amount","status","date_time"]
    list_filter = ["status","operation_type","method"]
    search_fields = ["patient__user__username","reason"]