#!/usr/bin/env python
"""Script pour créer les fonctions par défaut"""
import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from apps.personnel.models import Fonction

# Créer des fonctions par défaut
fonctions = [
    {'nom': 'Vendeur', 'description': 'Responsable des ventes', 'salaire_base': 50000},
    {'nom': 'Caissier', 'description': 'Gestionnaire de caisse', 'salaire_base': 55000},
    {'nom': 'Gestionnaire de stock', 'description': 'Gestion des produits', 'salaire_base': 60000},
    {'nom': 'Superviseur', 'description': 'Supervision generale', 'salaire_base': 80000},
    {'nom': 'Chauffeur', 'description': 'Livraison et transport', 'salaire_base': 45000},
    {'nom': 'Maintenancier', 'description': 'Maintenance et reparations', 'salaire_base': 50000},
    {'nom': 'Agent de nettoyage', 'description': 'Hygiene et propret', 'salaire_base': 40000},
    {'nom': 'Secretaire', 'description': 'Accueil et administration', 'salaire_base': 55000},
]

print("=== Création des fonctions ===")
for f in fonctions:
    fonction, created = Fonction.objects.get_or_create(
        nom=f['nom'],
        defaults={
            'description': f['description'],
            'salaire_base': f['salaire_base'],
            'est_active': True
        }
    )
    if created:
        print(f'Crée: {fonction.nom}')
    else:
        print(f'Existe déjà: {fonction.nom}')

print(f'\nTotal des fonctions: {Fonction.objects.count()}')
print("=== Terminé ===")

