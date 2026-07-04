"""
Commande : python manage.py seed
Peuple la base avec des données de démonstration cohérentes.
Idempotente : ne recrée pas ce qui existe déjà.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils.text import slugify

User = get_user_model()


def create_user(username, email, password, **kwargs):
    if User.objects.filter(username=username).exists():
        return User.objects.get(username=username), False
    u = User(username=username, email=email, **kwargs)
    u.set_password(password)
    u.save()
    return u, True


class Command(BaseCommand):
    help = "Insère des données de démonstration dans la base."

    def handle(self, *args, **options):
        from apps.accounts.models import Workspace, SuperAdmin, Admin
        from apps.patients.models import (
            Specialty, Patient, Doctor, Accountant,
            MedicalRecord, Drug, HealthData
        )
        from apps.pharmacy.models import Pharmacy
        from apps.subscriptions.models import SubscriptionPlan

        self.stdout.write("🌱  Seeding SantéMobile CMR…")

        # --- Workspace ---
        ws, _ = Workspace.objects.get_or_create(
            slug="yaounde-centre",
            defaults={"name":"Espace Santé Yaoundé-Centre","city":"Yaoundé","status":"active"}
        )
        ws2, _ = Workspace.objects.get_or_create(
            slug="douala-akwa",
            defaults={"name":"Clinique Mobile Douala-Akwa","city":"Douala","status":"active"}
        )

        # --- Spécialités ---
        specs = {}
        for label in ["Médecine générale","Pédiatrie","Cardiologie","Gynécologie","Dermatologie"]:
            s, _ = Specialty.objects.get_or_create(label=label)
            specs[label] = s

        # --- SuperAdmin ---
        u_sa, new = create_user("superadmin","super@santemobile.cm","super123",
                                first_name="Chef", last_name="Plateforme", is_superuser=True, is_staff=True)
        if new: SuperAdmin.objects.create(user=u_sa, level="owner")

        # --- Admin workspace ---
        u_adm, new = create_user("admin_yaounde","admin@santemobile.cm","admin123",
                                 first_name="Mireille", last_name="Etoa")
        if new: Admin.objects.create(user=u_adm, workspace=ws)

        # --- Médecins ---
        u_doc1, new = create_user("paul_ngono","paul.ngono@santemobile.cm","medecin123",
                                  first_name="Paul", last_name="Ngono")
        if new:
            doc1 = Doctor.objects.create(user=u_doc1, workspace=ws, tarif=5000, mat="CM-2019-0042")
            doc1.specialties.add(specs["Médecine générale"])

        u_doc2, new = create_user("awa_mbarga","awa.mbarga@santemobile.cm","medecin123",
                                  first_name="Awa", last_name="Mbarga")
        if new:
            doc2 = Doctor.objects.create(user=u_doc2, workspace=ws, tarif=6500)
            doc2.specialties.add(specs["Pédiatrie"])

        # --- Comptable ---
        u_cpt, new = create_user("sandra_eyenga","sandra.eyenga@santemobile.cm","compta123",
                                 first_name="Sandra", last_name="Eyenga")
        if new: Accountant.objects.create(user=u_cpt, workspace=ws)

        # --- Patient ---
        u_pat, new = create_user("brice_talla","brice.talla@gmail.com","patient123",
                                 first_name="Brice", last_name="Talla", gender="M")
        if new:
            pat = Patient.objects.create(user=u_pat, blood_type="O", rhesus="positive",
                                         height=178, weight=74, district="Mfoundi")
            MedicalRecord.objects.create(patient=pat)
            # Constantes vitales de démo
            for data in [
                {"type":"blood_pressure","value":{"systolic":125,"diastolic":82}},
                {"type":"blood_glucose","value":{"value":95,"unit":"mg/dL"}},
                {"type":"temperature","value":{"value":37.1,"unit":"°C"}},
                {"type":"weight","value":{"value":74,"unit":"kg"}},
            ]:
                HealthData.objects.create(patient=pat, source="manual", **data)

        # --- Médicaments ---
        Drug.objects.get_or_create(
            name="Paracétamol 500mg",
            defaults={"format":"comprimé","description":"Antalgique et antipyrétique",
                      "capacity":{"quantity":500,"unit":"mg"}}
        )
        Drug.objects.get_or_create(
            name="Amoxicilline 250mg",
            defaults={"format":"sirop","description":"Antibiotique pénicilline",
                      "capacity":{"quantity":250,"unit":"mg"}}
        )
        Drug.objects.get_or_create(
            name="Metformine 500mg",
            defaults={"format":"comprimé","description":"Antidiabétique oral",
                      "capacity":{"quantity":500,"unit":"mg"}}
        )

        # --- Pharmacies ---
        Pharmacy.objects.get_or_create(
            name="Pharmacie Centrale Yaoundé",
            defaults={"latitude":3.8667,"longitude":11.5167,"district":"Mfoundi",
                      "address":"Avenue Kennedy, Yaoundé","phone":"+237 222 23 45 67",
                      "is_open_24h":True}
        )
        Pharmacy.objects.get_or_create(
            name="Pharmacie du Marché Mokolo",
            defaults={"latitude":3.8800,"longitude":11.5100,"district":"Mfoundi",
                      "address":"Rue Mokolo, Yaoundé","phone":"+237 222 31 22 11",
                      "is_open_24h":False}
        )

        # --- Plans d'abonnement ---
        SubscriptionPlan.objects.get_or_create(
            name="Individuel",
            defaults={"price_cfa":1500,"duration_days":30,
                      "description":"Accès individuel aux consultations à tarif réduit."}
        )
        SubscriptionPlan.objects.get_or_create(
            name="Famille",
            defaults={"price_cfa":3000,"duration_days":30,
                      "description":"Jusqu'à 5 membres bénéficient des tarifs préférentiels."}
        )

        self.stdout.write(self.style.SUCCESS("✅  Seed terminé. Comptes de démo :"))
        self.stdout.write("  superadmin / super123")
        self.stdout.write("  admin_yaounde / admin123")
        self.stdout.write("  paul_ngono / medecin123")
        self.stdout.write("  awa_mbarga / medecin123")
        self.stdout.write("  sandra_eyenga / compta123")
        self.stdout.write("  brice_talla / patient123")