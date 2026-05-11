#!/usr/bin/env python3
\"\"\"Script pour créer des engins de test.\"\"\"
import os
import sys
import django
from datetime import date

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from apps.logistics.models import Engin
from apps.stocks.models import Stock

def create_engins():
    # Créer stock si besoin
    stock, _ = Stock.objects.get_or_create(nom='Stock Principal', defaults={'zone': None})
    
    engins_data = [
        {'immatriculation': 'AB-123-AA', 'marque': 'Toyota', 'modele': 'Hilux', 'type': 'camion', 'statut': 'disponible', 'stock_affecte': stock},
        {'immatriculation': 'CD-456-BB', 'marque': 'Mercedes', 'modele': 'Sprinter', 'type': 'camion', 'statut': 'disponible', 'stock_affecte': stock},
        {'immatriculation': 'EF-789-CC', 'marque': 'Peugeot', 'modele': '301', 'type': 'voiture', 'statut': 'disponible', 'stock_affecte': stock},
        {'immatriculation': 'GH-012-DD', 'marque': 'Yamaha', 'modele': 'DT125', 'type': 'moto', 'statut': 'en_service', 'stock_affecte': stock},
        {'immatriculation': 'IJ-345-EE', 'marque': 'John Deere', 'modele': 'Tracteur 5075', 'type': 'tracteur', 'statut': 'maintenance', 'stock_affecte': stock},
    ]
    
    created = 0
    for data in engins_data:
        engin, c = Engin.objects.get_or_create(
            immatriculation=data['immatriculation'],
            defaults=data
        )
        if c:
            created += 1
            print(f"✅ Créé: {engin}")
        else:
            print(f"ℹ️ Existait: {engin}")
    
    print(f"\n🚛 {created} engins créés. Total: {Engin.objects.count()}. Disponibles: {Engin.objects.filter(statut='disponible').count()}")

if __name__ == '__main__':
    create_engins()

