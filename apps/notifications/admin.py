from django.contrib import admin
from .models import Reminder
@admin.register(Reminder)
class ReminderAdmin(admin.ModelAdmin):
    list_display = ["patient","channel","scheduled_at","status"]
    list_filter = ["channel","status"]