#!/usr/bin/env python
"""Script to create test types de contrat"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(__file__))
django.setup()

from apps.finance.models import TypeContrat

# Create test types de contrat if they don't exist
types_contrat = [
    {'nom': 'CDI', 'duree_essai_jours': 90, 'description': 'Contrat à Durée Indéterminée'},
    {'nom': 'CDD', 'duree_essai_jours': 7, 'description': 'Contrat à Durée Déterminée'},
    {'nom': 'Freelance', 'duree_essai_jours': 0, 'description': 'Travailleur indépendant'},
    {'nom': 'Intérim', 'duree_essai_jours': 0, 'description': 'Contrat d\'intérim'},
    {'nom': 'Stage', 'duree_essai_jours': 0, 'description': 'Contrat de stage'},
    {'nom': 'Temps partiel', 'duree_essai_jours': 30, 'description': 'Contrat à temps partiel'},
    {'nom': 'Contrat local', 'duree_essai_jours': 60, 'description': 'Contrat de travail local'},
]

created = 0
for type_data in types_contrat:
    nom = type_data['nom']
    if not TypeContrat.objects.filter(nom=nom).exists():
        TypeContrat.objects.create(**type_data)
        print(f"Created type contrat: {nom}")
        created += 1
    else:
        print(f"Type contrat already exists: {nom}")

print(f"\nTotal types contrat created: {created}")
print(f"Total types contrat in database: {TypeContrat.objects.count()}")

