from django.contrib import admin
from .models import DiagnosisSuggestion, ImageAnalysis, ChronicAlert, TriageSession

@admin.register(ChronicAlert)
class ChronicAlertAdmin(admin.ModelAdmin):
    list_display = ["patient","alert_type","risk_score","acknowledged","triggered_at"]
    list_filter = ["acknowledged","alert_type"]

admin.site.register(DiagnosisSuggestion)
admin.site.register(ImageAnalysis)
admin.site.register(TriageSession)