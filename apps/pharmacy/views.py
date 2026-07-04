from rest_framework import viewsets, permissions
from .models import Pharmacy
from .serializers import PharmacySerializer

class PharmacyViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Pharmacy.objects.all().order_by("name")
    serializer_class = PharmacySerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["district","is_open_24h"]
    search_fields = ["name","address","district"]