#!/usr/bin/env python3
"""
Créer employés test (Salarie)
"""
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django
django.setup()

from apps.finance.models import Salarie, TypeContrat
from apps.users.models import User
from django.contrib.auth.hashers import make_password

# Créer types contrat si vides
if not TypeContrat.objects.exists():
    TypeContrat.objects.create(nom="CDI", duree_essai_jours=90)
    TypeContrat.objects.create(nom="CDD", duree_essai_jours=30)
    TypeContrat.objects.create(nom="Stage", duree_essai_jours=0)
    print("✅ Types contrat créés")

# Créer employés test
employees_data = [
    {'username': 'hr.manager', 'first_name': 'Awa', 'last_name': 'DIOP', 'email': 'hr@gestion.com', 'role': 'directeur', 'salaire_base': 500000},
    {'username': 'caissier1', 'first_name': 'Mamadou', 'last_name': 'BA', 'email': 'caissier1@gestion.com', 'role': 'caissier', 'salaire_base': 150000},
    {'username': 'chauffeur1', 'first_name': 'Ibrahima', 'last_name': 'NDIAYE', 'email': 'chauffeur1@gestion.com', 'role': 'chauffeur', 'salaire_base': 180000, 'numero_permis': 'ABC123'},
    {'username': 'vendeur1', 'first_name': 'Fatou', 'last_name': 'SOW', 'email': 'vendeur1@gestion.com', 'role': 'vendeur', 'salaire_base': 120000},
]

for data in employees_data:
    if not User.objects.filter(username=data['username']).exists():
        user = User.objects.create_user(
            username=data['username'],
            email=data['email'],
            password='test123456',
            first_name=data['first_name'],
            last_name=data['last_name']
        )
        type_contrat = TypeContrat.objects.first()
        salarie = Salarie.objects.create(
            user=user,
            type_contrat=type_contrat,
            role=data['role'],
            date_embauche=date.today(),
            salaire_base=data['salaire_base'],
            numero_cnps=f"CNPS{data['username'].upper()}",
            numero_permis=data.get('numero_permis', ''),
            statut='actif'
        )
        print(f"✅ Employé {data['first_name']} {data['last_name']} ({data['role']}) créé")
    else:
        print(f"⚠️ {data['username']} existe déjà")

print("\n🚀 Testez maintenant: http://127.0.0.1:8000/api/personnel/personnel/?role=caissier")
print("Login: hr.manager / test123456")
