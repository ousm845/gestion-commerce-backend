#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.finance.models import TypeContrat

types = [
    {'nom': 'CDI', 'duree_essai_jours': 90, 'description': 'Contrat à Durée Indéterminée'},
    {'nom': 'CDD', 'duree_essai_jours': 7, 'description': 'Contrat à Durée Déterminée'},
    {'nom': 'Freelance', 'duree_essai_jours': 0, 'description': 'Travailleur indépendant'},
    {'nom': 'Intérim', 'duree_essai_jours': 0, 'description': 'Contrat interim'},
    {'nom': 'Stage', 'duree_essai_jours': 0, 'description': 'Contrat de stage'},
    {'nom': 'Temps partiel', 'duree_essai_jours': 30, 'description': 'Contrat à temps partiel'},
]

for t in types:
    TypeContrat.objects.get_or_create(nom=t['nom'], defaults=t)

print('Types de contrat créés:', list(TypeContrat.objects.values_list('nom', flat=True)))

