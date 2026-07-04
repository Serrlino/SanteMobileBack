from rest_framework.routers import DefaultRouter
from .views import PlanViewSet, SubscriptionViewSet
router = DefaultRouter()
router.register("subscription-plans", PlanViewSet, basename="plan")
router.register("subscriptions", SubscriptionViewSet, basename="subscription")
urlpatterns = router.urls