from django.db import models
from apps.accounts.models import User, Workspace


class Specialty(models.Model):
    label = models.CharField(max_length=100)
    description = models.TextField(blank=True, default="")
    class Meta:
        db_table = "patient_specialty"
    def __str__(self): return self.label


class Patient(models.Model):
    BLOOD_TYPES = [("A","A"),("B","B"),("AB","AB"),("O","O"),("","Inconnu")]
    RHESUS = [("positive","+"),("negative","-"),("","Inconnu")]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="patient_profile")
    blood_type = models.CharField(max_length=3, choices=BLOOD_TYPES, blank=True, default="")
    rhesus = models.CharField(max_length=10, choices=RHESUS, blank=True, default="")
    height = models.FloatField(null=True, blank=True)
    weight = models.FloatField(null=True, blank=True)
    # Ajout cohérent avec l'épidémio et le formulaire d'inscription
    district = models.CharField(max_length=100, blank=True, default="")
    class Meta:
        db_table = "patient_patient"
    def __str__(self): return str(self.user)


class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="doctor_profile")
    # UNIQUE retiré : une clinique peut avoir plusieurs médecins
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name="doctors")
    mat = models.CharField(max_length=50, blank=True, null=True)
    specialties = models.ManyToManyField(Specialty, through="DoctorSpecialty",
                                          related_name="doctors", blank=True)
    tarif = models.DecimalField(max_digits=10, decimal_places=2, default=5000)
    class Meta:
        db_table = "patient_doctor"
    def __str__(self): return f"Dr. {self.user}"


class DoctorSpecialty(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    specialty = models.ForeignKey(Specialty, on_delete=models.CASCADE)
    class Meta:
        db_table = "patient_doctor_specialties"
        unique_together = ("doctor","specialty")


class Accountant(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="accountant_profile")
    # UNIQUE retiré : plusieurs comptables possibles par workspace
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name="accountants")
    class Meta:
        db_table = "patient_accountant"
    def __str__(self): return str(self.user)


class MedicalRecord(models.Model):
    patient = models.OneToOneField(Patient, on_delete=models.CASCADE, related_name="medical_record")
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        db_table = "patient_medicalrecord"


class Document(models.Model):
    DOC_TYPES = [("xray","Radio"),("ecg","ECG"),("blood_smear","Frottis sanguin"),
                 ("lab_result","Résultat labo"),("note_scan","Note numérisée"),("other","Autre")]
    medical_record = models.ForeignKey(MedicalRecord, on_delete=models.CASCADE, related_name="documents")
    doc_type = models.CharField(max_length=30, choices=DOC_TYPES)
    file_path = models.TextField()
    file_hash = models.CharField(max_length=64, blank=True, default="")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    ocr_text = models.TextField(blank=True, default="")
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    class Meta:
        db_table = "patient_document"


class HealthData(models.Model):
    SOURCES = [("manual","Manuel"),("device","Appareil"),("imported","Importé")]
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="health_data")
    type = models.CharField(max_length=50)
    value = models.JSONField()
    date_time = models.DateTimeField(auto_now_add=True)
    source = models.CharField(max_length=30, choices=SOURCES, default="manual")
    class Meta:
        db_table = "patient_healthdata"
        indexes = [
            models.Index(fields=["patient","type"], name="idx_healthdata_patient_type"),
            models.Index(fields=["date_time"], name="idx_healthdata_datetime"),
        ]


class Drug(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, default="")
    format = models.CharField(max_length=50)
    capacity = models.JSONField(default=dict)
    class Meta:
        db_table = "patient_drug"
    def __str__(self): return self.name


class Treatment(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="treatments")
    drug = models.ForeignKey(Drug, on_delete=models.RESTRICT, related_name="treatments")
    # Lien direct à la consultation (table prescription supprimée — v1 simplifiée)
    consultation = models.ForeignKey(
        "consultations.Consultation", on_delete=models.SET_NULL,
        null=True, blank=True, related_name="treatments"
    )
    dose = models.JSONField(default=dict)
    frequency = models.CharField(max_length=50, blank=True, default="")
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    active = models.BooleanField(default=True)
    class Meta:
        db_table = "patient_treatment"


class Warning(models.Model):
    SOURCES = [("doctor","Médecin"),("ai_chronic","IA chronique"),
               ("ai_diagnosis","IA diagnostic"),("system","Système")]
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="warnings")
    source = models.CharField(max_length=30, choices=SOURCES, default="doctor")
    reason = models.TextField()
    action = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        db_table = "patient_warning"