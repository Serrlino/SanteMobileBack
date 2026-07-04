from rest_framework.routers import DefaultRouter
from .views import DiagnosisSuggestionViewSet, ChronicAlertViewSet, TriageSessionViewSet
router = DefaultRouter()
router.register("ai/diagnosis", DiagnosisSuggestionViewSet, basename="ai-diagnosis")
router.register("ai/chronic-alerts", ChronicAlertViewSet, basename="ai-chronic")
router.register("ai/triage", TriageSessionViewSet, basename="ai-triage")
urlpatterns = router.urls