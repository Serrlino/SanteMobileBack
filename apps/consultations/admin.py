from django.contrib import admin
from .models import Reservation, Consultation, Message

@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ["patient","doctor","consultation_date","consult_type","status"]
    list_filter = ["status","consult_type","consultation_date"]

@admin.register(Consultation)
class ConsultationAdmin(admin.ModelAdmin):
    list_display = ["id","reservation","status","start_time","end_time"]
    list_filter = ["status"]

admin.site.register(Message)