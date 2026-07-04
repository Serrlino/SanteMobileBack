from rest_framework import viewsets, generics, permissions
from apps.accounts.permissions import IsPatient
from .models import SubscriptionPlan, PatientSubscription
from .serializers import PlanSerializer, SubscriptionSerializer

class PlanViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = SubscriptionPlan.objects.all()
    serializer_class = PlanSerializer
    permission_classes = [permissions.IsAuthenticated]

class SubscriptionViewSet(viewsets.ModelViewSet):
    serializer_class = SubscriptionSerializer
    permission_classes = [IsPatient]
    def get_queryset(self):
        return self.request.user.patient_profile.subscriptions.all().order_by("-start_date")
    def perform_create(self, serializer):
        serializer.save(patient=self.request.user.patient_profile)