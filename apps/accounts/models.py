from django.contrib.auth.models import AbstractUser
from django.db import models

class Role(models.Model):
    label = models.CharField(max_length=50)
    description = models.TextField(blank=True, default="")
    class Meta:
        db_table = "account_role"
    def __str__(self): return self.label

class User(AbstractUser):
    GENDER_CHOICES = [("M","Masculin"),("F","Féminin"),("","Non précisé")]
    email = models.EmailField(unique=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True, default="")
    birthdate = models.DateField(null=True, blank=True)
    roles = models.ManyToManyField(Role, through="UserRole", related_name="users", blank=True)
    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["email"]
    class Meta:
        db_table = "account_user"
    def __str__(self): return self.get_full_name() or self.username

    @property
    def primary_role(self):
        if hasattr(self, "superadmin_profile"): return "superadmin"
        if hasattr(self, "admin_profile"): return "admin"
        if hasattr(self, "doctor_profile"): return "medecin"
        if hasattr(self, "accountant_profile"): return "comptable"
        if hasattr(self, "patient_profile"): return "patient"
        return "indefini"

class UserRole(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    class Meta:
        db_table = "account_user_roles"
        unique_together = ("user","role")

class Workspace(models.Model):
    STATUS = [("active","Actif"),("suspended","Suspendu"),
              ("pending_payment","En attente"),("closed","Fermé")]
    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True, default="")
    logo_path = models.TextField(blank=True, default="")
    city = models.CharField(max_length=100, blank=True, default="")
    country = models.CharField(max_length=60, default="Cameroun")
    status = models.CharField(max_length=20, choices=STATUS, default="pending_payment")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        db_table = "account_workspace"
    def __str__(self): return self.name

class SuperAdmin(models.Model):
    LEVEL = [("owner","Propriétaire"),("staff","Staff")]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="superadmin_profile")
    level = models.CharField(max_length=20, choices=LEVEL, default="staff")
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        db_table = "patient_superadmin"

class Admin(models.Model):
    STATUS = [("active","Actif"),("suspended","Suspendu")]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="admin_profile")
    workspace = models.OneToOneField(Workspace, on_delete=models.CASCADE, related_name="admin")
    status = models.CharField(max_length=15, choices=STATUS, default="active")
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        db_table = "patient_admin"
    def __str__(self): return f"Admin: {self.user} — {self.workspace}"