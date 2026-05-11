#!/usr/bin/env python3
\"\"\"Crée Salarie pour le premier user (admin test)\"\"\"
import os
import sys
import django
from django.utils import timezone
from datetime import date

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.contrib.auth import get_user_model
from apps.finance.models import Salarie, TypeContrat

User = get_user_model()

# Premier user
users = User.objects.all()[:1]
if not users:
    print("❌ Aucun user trouvé. Créez-en un d'abord.")
    sys.exit(1)

user = users[0]
print(f"👤 User: {user.username} (ID: {user.id})")

# Créer TypeContrat si manquant
type_contrat, created = TypeContrat.objects.get_or_create(
    nom="CDI Test",
    defaults={'duree_essai_jours': 30}
)
if created:
    print("✅ TypeContrat 'CDI Test' créé")

# Créer Salarie
salarie, created = Salarie.objects.get_or_create(
    user=user,
    defaults={
        'type_contrat': type_contrat,
        'role': 'autre',
        'statut': Salarie.Statut.ACTIF,
        'date_embauche': date.today(),
        'salaire_base': 250000,
        'is_disponible': True,
    }
)

if created:
    print("✅ Salarie créé pour", user.username)
else:
    print("ℹ️ Salarie existait déjà pour", user.username)
    print("  Role:", salarie.role, "Salaire:", salarie.salaire_base)

print("\n🎉 Pointage maintenant fonctionnel ! Testez dans frontend.")
print("Exécutez: python create_my_salarie.py")
