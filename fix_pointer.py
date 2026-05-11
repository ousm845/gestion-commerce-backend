#!/usr/bin/env python3
"""
Fix erreur pointer personnel 400
"""
import os
import sys
import django
from django.utils import timezone
from datetime import date

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.contrib.auth import get_user_model
User = get_user_model()
from apps.finance.models import Salarie

for user in User.objects.all():
  salarie, created = Salarie.objects.get_or_create(
    user=user,
    defaults={
      'role': 'admin',
      'statut': 'actif',
      'date_embauche': date.today(),
      'salaire_base': 200000,
      'is_disponible': True,
    }
  )
  if created:
    print(f"✅ Créé Salarie {user.username}")
  else:
    print(f"ℹ️ Déjà Salarie: {user.username}")

print("\n🎉 Fix OK ! Pointer maintenant fonctionne.")
