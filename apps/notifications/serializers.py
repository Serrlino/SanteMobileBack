from rest_framework import serializers
from .models import Reminder

class ReminderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reminder
        fields = ["id","patient","treatment","channel","scheduled_at","status","sent_at"]
        read_only_fields = ["id","sent_at"]