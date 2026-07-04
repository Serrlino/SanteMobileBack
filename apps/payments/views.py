from rest_framework import viewsets, permissions
from rest_framework.response import Response
from rest_framework.decorators import action
from apps.accounts.permissions import IsAccountant, IsAdminOrSuperAdmin, IsPatient
from .models import Transaction
from .serializers import TransactionSerializer

class TransactionViewSet(viewsets.ModelViewSet):
    serializer_class = TransactionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.primary_role == "patient":
            return user.patient_profile.transactions.all().order_by("-date_time")
        if user.primary_role in ("comptable","admin","superadmin"):
            qs = Transaction.objects.all().order_by("-date_time")
            workspace = self.request.query_params.get("workspace")
            if workspace:
                qs = qs.filter(patient__reservations__doctor__workspace_id=workspace).distinct()
            return qs
        return Transaction.objects.none()

    def get_permissions(self):
        if self.action in ("create","update","partial_update"):
            return [IsAccountant()]
        return [permissions.IsAuthenticated()]

    @action(detail=False, methods=["get"], url_path="summary")
    def summary(self, request):
        qs = self.get_queryset().filter(status="completed")
        total = sum(t.final_amount for t in qs)
        by_type = {}
        for t in qs:
            by_type[t.operation_type] = by_type.get(t.operation_type, 0) + float(t.final_amount)
        return Response({"total": float(total), "by_type": by_type, "count": qs.count()})