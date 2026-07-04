from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import (
    PatientViewSet, DoctorViewSet, SpecialtyViewSet,
    MyHealthDataViewSet, DrugViewSet, TreatmentViewSet,
    DocumentUploadView,
)

router = DefaultRouter()
router.register("patients",    PatientViewSet,      basename="patient")
router.register("doctors",     DoctorViewSet,       basename="doctor")
router.register("specialties", SpecialtyViewSet,    basename="specialty")
router.register("health-data", MyHealthDataViewSet, basename="healthdata")
router.register("drugs",       DrugViewSet,         basename="drug")
router.register("treatments",  TreatmentViewSet,    basename="treatment")

urlpatterns = router.urls + [
    # Upload de document : POST multipart avec champ 'file' + 'doc_type'
    path(
        "patients/<int:patient_id>/documents/upload/",
        DocumentUploadView.as_view(),
        name="document-upload",
    ),
]
