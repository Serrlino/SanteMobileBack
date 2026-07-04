from django.contrib import admin
from .models import Patient, Doctor, Accountant, Specialty, MedicalRecord, HealthData, Drug, Treatment, Warning

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ["user","blood_type","district"]
    search_fields = ["user__username","user__email","district"]

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ["user","workspace","tarif"]
    list_filter = ["workspace","specialties"]

admin.site.register(Specialty)
admin.site.register(Accountant)
admin.site.register(MedicalRecord)
admin.site.register(Drug)

@admin.register(HealthData)
class HealthDataAdmin(admin.ModelAdmin):
    list_display = ["patient","type","date_time","source"]
    list_filter = ["type","source"]

@admin.register(Treatment)
class TreatmentAdmin(admin.ModelAdmin):
    list_display = ["patient","drug","frequency","active"]
    list_filter = ["active"]

admin.site.register(Warning)