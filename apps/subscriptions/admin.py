from django.contrib import admin
from .models import SubscriptionPlan, PatientSubscription
admin.site.register(SubscriptionPlan)
@admin.register(PatientSubscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ["patient","plan","start_date","end_date","status"]
    list_filter = ["status"]