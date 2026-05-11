#!/usr/bin/env python3
"""Fix pointer 400 pour tous users"""
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from apps.users.models import User
from apps.finance.models import Salarie
from apps.logistics.models import Chauffeur

for user in User.objects.all():
  salarie, created = Salarie.objects.get_or_create(
    user=user,
    defaults={
      'role': 'autre' if not Chauffeur.objects.filter(user=user).exists() else 'chauffeur',
      'statut': 'actif',
      'date_embauche': date.today(),
      'salaire_base': 100000,
      'is_disponible': True
    }
  )
  if created:
    print(f"✅ Créé Salarie pour {user.username}")
  else:
    print(f"ℹ️ {user.username} déjà Salarie")

print("Fix OK ! Pointer maintenant fonctionnel.")
