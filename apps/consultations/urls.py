from rest_framework.routers import DefaultRouter
from .views import ReservationViewSet, ConsultationViewSet

router = DefaultRouter()
router.register("reservations", ReservationViewSet, basename="reservation")
router.register("consultations", ConsultationViewSet, basename="consultation")

urlpatterns = router.urls
