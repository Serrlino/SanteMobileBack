from rest_framework import viewsets, permissions
from apps.accounts.permissions import IsPatient
from .models import Reminder
from .serializers import ReminderSerializer

class ReminderViewSet(viewsets.ModelViewSet):
    serializer_class = ReminderSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_queryset(self):
        user = self.request.user
        if user.primary_role == "patient":
            return user.patient_profile.reminders.all().order_by("scheduled_at")
        return Reminder.objects.none()
    def perform_create(self, serializer):
        serializer.save(patient=self.request.user.patient_profile)