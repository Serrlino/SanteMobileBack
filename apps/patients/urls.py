from rest_framework.routers import DefaultRouter
from .views import PatientViewSet, DoctorViewSet, SpecialtyViewSet, MyHealthDataViewSet, DrugViewSet, TreatmentViewSet

router = DefaultRouter()
router.register("patients", PatientViewSet, basename="patient")
router.register("doctors", DoctorViewSet, basename="doctor")
router.register("specialties", SpecialtyViewSet, basename="specialty")
router.register("health-data", MyHealthDataViewSet, basename="healthdata")
router.register("drugs", DrugViewSet, basename="drug")
router.register("treatments", TreatmentViewSet, basename="treatment")

urlpatterns = router.urls