"""
python manage.py seed
Données de démonstration complètes — SantéMobile CMR v2
Idempotente : les entrées existantes ne sont pas recréées.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import date, timedelta
import random

User = get_user_model()


def make_user(username, email, password, first_name, last_name,
              gender="M", birthdate=None, **kwargs):
    if User.objects.filter(username=username).exists():
        return User.objects.get(username=username), False
    u = User(username=username, email=email,
             first_name=first_name, last_name=last_name,
             gender=gender, birthdate=birthdate, **kwargs)
    u.set_password(password)
    u.save()
    return u, True


class Command(BaseCommand):
    help = "Seed complet : workspaces, médecins, patients, médicaments, pharmacies, plans."

    def handle(self, *args, **options):
        from apps.accounts.models import Workspace, SuperAdmin, Admin
        from apps.patients.models import (
            Specialty, Patient, Doctor, Accountant,
            MedicalRecord, Drug, HealthData, Treatment, Warning
        )
        from apps.pharmacy.models import Pharmacy
        from apps.subscriptions.models import SubscriptionPlan

        ok  = self.style.SUCCESS
        info = self.style.WARNING

        self.stdout.write(info("🌱  Seeding SantéMobile CMR — version complète…"))

        # ══════════════════════════════════════════════
        # 1. SUPER ADMIN
        # ══════════════════════════════════════════════
        u_sa, new = make_user(
            "superadmin", "super@santemobile.cm", "Super@2026!",
            "Chef", "Plateforme", gender="M",
            is_superuser=True, is_staff=True
        )
        if new:
            SuperAdmin.objects.create(user=u_sa, level="owner")
            self.stdout.write(ok("  ✅ SuperAdmin créé"))

        # ══════════════════════════════════════════════
        # 2. WORKSPACES
        # ══════════════════════════════════════════════
        WS_DATA = [
            dict(slug="yaounde-centre",    name="Espace Santé Yaoundé-Centre",    city="Yaoundé"),
            dict(slug="douala-akwa",       name="Clinique Mobile Douala-Akwa",    city="Douala"),
            dict(slug="bafoussam-ouest",   name="Centre Médical Bafoussam-Ouest", city="Bafoussam"),
        ]
        workspaces = []
        for wd in WS_DATA:
            ws, new = Workspace.objects.get_or_create(
                slug=wd["slug"],
                defaults={**wd, "country": "Cameroun", "status": "active"}
            )
            workspaces.append(ws)
            if new: self.stdout.write(ok(f"  ✅ Workspace : {ws.name}"))

        # ══════════════════════════════════════════════
        # 3. SPÉCIALITÉS (10)
        # ══════════════════════════════════════════════
        SPECS = [
            "Médecine générale", "Pédiatrie", "Cardiologie",
            "Gynécologie-Obstétrique", "Dermatologie", "Ophtalmologie",
            "Neurologie", "Pneumologie", "Endocrinologie", "Orthopédie",
        ]
        specs = {}
        for label in SPECS:
            s, _ = Specialty.objects.get_or_create(label=label)
            specs[label] = s
        self.stdout.write(ok(f"  ✅ {len(SPECS)} spécialités"))

        # ══════════════════════════════════════════════
        # 4. ADMINS + COMPTABLES (1 par workspace)
        # ══════════════════════════════════════════════
        ADMINS = [
            ("mireille_etoa",   "mireille.etoa@santemobile.cm",   "Mireille", "Etoa",   "F", workspaces[0]),
            ("pierre_mballa",   "pierre.mballa@santemobile.cm",   "Pierre",   "Mballa", "M", workspaces[1]),
            ("claire_nkeng",    "claire.nkeng@santemobile.cm",    "Claire",   "Nkeng",  "F", workspaces[2]),
        ]
        for uname, email, fn, ln, g, ws in ADMINS:
            u, new = make_user(uname, email, "Admin@2026!", fn, ln, gender=g)
            if new:
                Admin.objects.create(user=u, workspace=ws)
                self.stdout.write(ok(f"  ✅ Admin : {fn} {ln} → {ws.name}"))

        ACCOUNTANTS = [
            ("sandra_eyenga",  "sandra.eyenga@santemobile.cm",  "Sandra",  "Eyenga",  "F", workspaces[0]),
            ("jean_fotso",     "jean.fotso@santemobile.cm",     "Jean",    "Fotso",   "M", workspaces[1]),
            ("alice_wandji",   "alice.wandji@santemobile.cm",   "Alice",   "Wandji",  "F", workspaces[2]),
        ]
        for uname, email, fn, ln, g, ws in ACCOUNTANTS:
            u, new = make_user(uname, email, "Compta@2026!", fn, ln, gender=g)
            if new:
                Accountant.objects.create(user=u, workspace=ws)
                self.stdout.write(ok(f"  ✅ Comptable : {fn} {ln}"))

        # ══════════════════════════════════════════════
        # 5. MÉDECINS (3 par workspace = 9 total)
        # ══════════════════════════════════════════════
        DOCTORS = [
            # Yaoundé
            ("paul_ngono",    "paul.ngono@santemobile.cm",    "Paul",    "Ngono",    "M", workspaces[0], 5000,  "CM-2019-0042", ["Médecine générale", "Pneumologie"]),
            ("awa_mbarga",    "awa.mbarga@santemobile.cm",    "Awa",     "Mbarga",   "F", workspaces[0], 6500,  "CM-2020-0118", ["Pédiatrie"]),
            ("felix_ateba",   "felix.ateba@santemobile.cm",   "Félix",   "Ateba",    "M", workspaces[0], 8000,  "CM-2018-0075", ["Cardiologie", "Endocrinologie"]),
            # Douala
            ("chantal_biya",  "chantal.biya@santemobile.cm",  "Chantal", "Biya",     "F", workspaces[1], 7000,  "CM-2021-0203", ["Gynécologie-Obstétrique"]),
            ("samuel_ekwala", "samuel.ekwala@santemobile.cm", "Samuel",  "Ekwala",   "M", workspaces[1], 5500,  "CM-2017-0031", ["Médecine générale", "Dermatologie"]),
            ("rose_foning",   "rose.foning@santemobile.cm",   "Rose",    "Foning",   "F", workspaces[1], 9000,  "CM-2016-0009", ["Neurologie", "Ophtalmologie"]),
            # Bafoussam
            ("eric_kamga",    "eric.kamga@santemobile.cm",    "Éric",    "Kamga",    "M", workspaces[2], 5000,  "CM-2022-0315", ["Médecine générale"]),
            ("marie_tchamba", "marie.tchamba@santemobile.cm", "Marie",   "Tchamba",  "F", workspaces[2], 6000,  "CM-2020-0287", ["Gynécologie-Obstétrique", "Endocrinologie"]),
            ("boris_ndjomo",  "boris.ndjomo@santemobile.cm",  "Boris",   "Ndjomo",   "M", workspaces[2], 7500,  "CM-2015-0002", ["Orthopédie"]),
        ]
        doctors = []
        for uname, email, fn, ln, g, ws, tarif, mat, spec_labels in DOCTORS:
            u, new = make_user(uname, email, "Medecin@2026!", fn, ln, gender=g)
            if new:
                doc = Doctor.objects.create(user=u, workspace=ws, tarif=tarif, mat=mat)
                doc.specialties.set([specs[s] for s in spec_labels if s in specs])
                doctors.append(doc)
                self.stdout.write(ok(f"  ✅ Médecin : Dr. {fn} {ln} ({ws.city})"))
            else:
                try:
                    doctors.append(u.doctor_profile)
                except Exception:
                    pass

        # ══════════════════════════════════════════════
        # 6. MÉDICAMENTS (15)
        # ══════════════════════════════════════════════
        DRUGS = [
            ("Paracétamol 500mg",              "comprimé",  "Antalgique et antipyrétique",          {"quantity":500,"unit":"mg"}),
            ("Amoxicilline 250mg",             "sirop",     "Antibiotique pénicilline",              {"quantity":250,"unit":"mg"}),
            ("Metformine 500mg",               "comprimé",  "Antidiabétique oral",                   {"quantity":500,"unit":"mg"}),
            ("Amlodipine 5mg",                 "comprimé",  "Inhibiteur calcique — HTA",             {"quantity":5,"unit":"mg"}),
            ("Artémether/Luméfantrine 20/120mg","comprimé", "Antipaludique (Coartem)",               {"quantity":"20/120","unit":"mg"}),
            ("Oméprazole 20mg",                "gélule",    "Inhibiteur pompe à protons",            {"quantity":20,"unit":"mg"}),
            ("Ibuprofène 400mg",               "comprimé",  "Anti-inflammatoire AINS",               {"quantity":400,"unit":"mg"}),
            ("Salbutamol 100μg",               "spray",     "Bronchodilatateur — asthme",            {"quantity":100,"unit":"μg/dose"}),
            ("Insuline Glargine 100UI/ml",     "injection", "Insuline basale — diabète type 1/2",    {"quantity":100,"unit":"UI/ml"}),
            ("Lisinopril 10mg",                "comprimé",  "IEC — HTA et insuffisance cardiaque",   {"quantity":10,"unit":"mg"}),
            ("Atorvastatine 20mg",             "comprimé",  "Statine — hypercholestérolémie",        {"quantity":20,"unit":"mg"}),
            ("Cotrimoxazole 480mg",            "comprimé",  "Antibactérien — infections urinaires",  {"quantity":480,"unit":"mg"}),
            ("Zinc 20mg sirop",                "sirop",     "Complément minéral — diarrhées enfant", {"quantity":20,"unit":"mg/5ml"}),
            ("Vitamine D3 1000UI",             "comprimé",  "Supplément vitaminique",                {"quantity":1000,"unit":"UI"}),
            ("Fer + Acide Folique",            "comprimé",  "Anémie ferriprive — grossesse",         {"quantity":"200+0.25","unit":"mg"}),
        ]
        drug_objects = []
        for name, fmt, desc, cap in DRUGS:
            d, _ = Drug.objects.get_or_create(
                name=name,
                defaults={"format": fmt, "description": desc, "capacity": cap}
            )
            drug_objects.append(d)
        self.stdout.write(ok(f"  ✅ {len(DRUGS)} médicaments"))

        # ══════════════════════════════════════════════
        # 7. PHARMACIES (3)
        # ══════════════════════════════════════════════
        PHARMACIES = [
            ("Pharmacie Centrale Yaoundé",     3.8667,  11.5167, "Mfoundi",     "+237 222 23 45 67", True),
            ("Pharmacie du Port Douala",        4.0511,  9.7085,  "Wouri",       "+237 233 42 11 98", True),
            ("Pharmacie Populaire Bafoussam",  5.4737,  10.4179, "Mifi",        "+237 233 44 21 33", False),
        ]
        for name, lat, lon, dist, phone, h24 in PHARMACIES:
            Pharmacy.objects.get_or_create(
                name=name,
                defaults={"latitude":lat,"longitude":lon,"district":dist,
                          "phone":phone,"is_open_24h":h24}
            )
        self.stdout.write(ok("  ✅ 3 pharmacies"))

        # ══════════════════════════════════════════════
        # 8. PLANS D'ABONNEMENT (5)
        # ══════════════════════════════════════════════
        PLANS = [
            ("Gratuit",       0,      30,  "Accès limité : 1 consultation/mois."),
            ("Individuel",    1500,   30,  "Consultations à tarif réduit pour 1 personne."),
            ("Famille",       3000,   30,  "Jusqu'à 5 membres, tarifs préférentiels."),
            ("Premium",       5000,   30,  "Accès prioritaire, zéro délai d'attente."),
            ("Annuel Famille",25000,  365, "Abonnement famille sur 12 mois — 30 % d'économie."),
        ]
        for name, price, days, desc in PLANS:
            SubscriptionPlan.objects.get_or_create(
                name=name,
                defaults={"price_cfa": price, "duration_days": days, "description": desc}
            )
        self.stdout.write(ok("  ✅ 5 plans d'abonnement"))

        # ══════════════════════════════════════════════
        # 9. PATIENTS (15) + DONNÉES DE SANTÉ
        # ══════════════════════════════════════════════
        PATIENTS = [
            # (username, email, prénom, nom, genre, ddn, groupe, rhésus, taille, poids, district)
            ("brice_talla",    "brice.talla@gmail.com",      "Brice",    "Talla",    "M", date(1990,4,12), "O",  "positive", 178, 74,  "Mfoundi"),
            ("amina_njoya",    "amina.njoya@gmail.com",      "Amina",    "Njoya",    "F", date(1985,8,22), "A",  "positive", 162, 58,  "Mfoundi"),
            ("kevin_mbenga",   "kevin.mbenga@gmail.com",     "Kévin",    "Mbenga",   "M", date(1998,1,5),  "B",  "negative", 175, 68,  "Wouri"),
            ("grace_essomba",  "grace.essomba@gmail.com",    "Grâce",    "Essomba",  "F", date(1975,11,30),"AB", "positive", 158, 65,  "Mfoundi"),
            ("roger_atangana", "roger.atangana@gmail.com",   "Roger",    "Atangana", "M", date(1965,3,18), "O",  "negative", 170, 82,  "Mifi"),
            ("esther_fouda",   "esther.fouda@gmail.com",     "Esther",   "Fouda",    "F", date(1992,6,25), "A",  "negative", 165, 55,  "Wouri"),
            ("patrick_nkoa",   "patrick.nkoa@gmail.com",     "Patrick",  "Nkoa",     "M", date(1988,9,14), "B",  "positive", 180, 90,  "Mifi"),
            ("solange_manga",  "solange.manga@gmail.com",    "Solange",  "Manga",    "F", date(2000,2,8),  "O",  "positive", 160, 52,  "Mfoundi"),
            ("david_owona",    "david.owona@gmail.com",      "David",    "Owona",    "M", date(1972,7,19), "A",  "positive", 173, 78,  "Wouri"),
            ("lydie_nguele",   "lydie.nguele@gmail.com",     "Lydie",    "Nguele",   "F", date(1995,12,3), "O",  "negative", 167, 61,  "Mifi"),
            ("alain_zambo",    "alain.zambo@gmail.com",      "Alain",    "Zambo",    "M", date(1980,5,27), "AB", "positive", 176, 85,  "Mfoundi"),
            ("flora_bekono",   "flora.bekono@gmail.com",     "Flora",    "Bekono",   "F", date(1969,10,11),"B",  "positive", 155, 70,  "Wouri"),
            ("thierry_mendo",  "thierry.mendo@gmail.com",    "Thierry",  "Mendo",    "M", date(2001,3,30), "A",  "negative", 182, 75,  "Mifi"),
            ("nadege_tabi",    "nadege.tabi@gmail.com",      "Nadège",   "Tabi",     "F", date(1983,8,15), "O",  "positive", 163, 59,  "Mfoundi"),
            ("herve_nlend",    "herve.nlend@gmail.com",      "Hervé",    "Nlend",    "M", date(1977,1,22), "B",  "negative", 169, 72,  "Wouri"),
        ]

        # Données de santé réalistes par profil
        def health_entries(pat_id):
            """Génère 4-6 constantes vitales réalistes."""
            base = [
                ("blood_pressure",    {"systolic": random.randint(110,145), "diastolic": random.randint(70,95)}),
                ("blood_glucose",     {"value": round(random.uniform(80,160),1), "unit":"mg/dL"}),
                ("temperature",       {"value": round(random.uniform(36.4,37.8),1), "unit":"°C"}),
                ("weight",            {"value": random.randint(50,95), "unit":"kg"}),
                ("oxygen_saturation", {"value": random.randint(94,100)}),
            ]
            return base

        patients_created = 0
        for (uname, email, fn, ln, g, ddn, bt, rh, h, w, dist) in PATIENTS:
            u, new = make_user(uname, email, "Patient@2026!", fn, ln,
                               gender=g, birthdate=ddn)
            if new:
                pat = Patient.objects.create(
                    user=u, blood_type=bt, rhesus=rh,
                    height=h, weight=w, district=dist
                )
                rec = MedicalRecord.objects.create(patient=pat)
                # Constantes vitales
                for htype, hval in health_entries(pat.id):
                    HealthData.objects.create(
                        patient=pat, type=htype, value=hval, source="manual"
                    )
                # Avertissement aléatoire pour certains patients (HTA, diabète)
                if htype == "blood_pressure" and hval["systolic"] >= 140:
                    Warning.objects.create(
                        patient=pat, source="doctor",
                        reason=f"Tension élevée : {hval['systolic']}/{hval['diastolic']} mmHg",
                        action="Surveillance rapprochée recommandée."
                    )
                patients_created += 1
        self.stdout.write(ok(f"  ✅ {patients_created} patients créés avec constantes vitales"))

        # ══════════════════════════════════════════════
        # RÉSUMÉ
        # ══════════════════════════════════════════════
        self.stdout.write("\n" + self.style.SUCCESS("=" * 55))
        self.stdout.write(self.style.SUCCESS("  ✅  Seed terminé avec succès !"))
        self.stdout.write(self.style.SUCCESS("=" * 55))
        self.stdout.write("")
        self.stdout.write("  Comptes disponibles :")
        self.stdout.write("  ─────────────────────────────────────────────")
        self.stdout.write("  SUPER ADMIN   superadmin      / Super@2026!")
        self.stdout.write("  ADMIN         mireille_etoa   / Admin@2026!  (Yaoundé)")
        self.stdout.write("  ADMIN         pierre_mballa   / Admin@2026!  (Douala)")
        self.stdout.write("  ADMIN         claire_nkeng    / Admin@2026!  (Bafoussam)")
        self.stdout.write("  COMPTABLE     sandra_eyenga   / Compta@2026! (Yaoundé)")
        self.stdout.write("  MÉDECIN       paul_ngono      / Medecin@2026!")
        self.stdout.write("  MÉDECIN       awa_mbarga      / Medecin@2026!")
        self.stdout.write("  MÉDECIN       chantal_biya    / Medecin@2026!")
        self.stdout.write("  PATIENT       brice_talla     / Patient@2026!")
        self.stdout.write("  PATIENT       amina_njoya     / Patient@2026!")
        self.stdout.write("  ─────────────────────────────────────────────")
        self.stdout.write("  Tous les mots de passe respectent la politique :")
        self.stdout.write("  Majuscule + chiffre + symbole, min. 8 caractères.")