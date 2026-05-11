"""
Script pour créer des chauffeurs de test pour la gestion des engins.
Usage: python manage.py shell < create_chauffeurs.py
"""

import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.utils import timezone
from datetime import timedelta
from apps.logistics.models import Chauffeur
from apps.users.models import User

def create_chauffeurs():
    """Créer des chauffeurs de test"""
    
    # Liste des chauffeurs à créer
    chauffeurs_data = [
        {'nom': 'KOUASSI', 'prenom': 'Jean', 'telephone': '0759123456', 'permis': 'B123456'},
        {'nom': 'YAO', 'prenom': 'Pierre', 'telephone': '0759234567', 'permis': 'C234567'},
        {'nom': 'TRAORE', 'prenom': 'Mamadou', 'telephone': '0759345678', 'permis': 'D345678'},
        {'nom': 'KONE', 'prenom': 'Abdoulaye', 'telephone': '0759456789', 'permis': 'B456789'},
        {'nom': 'DIALLO', 'prenom': 'Moussa', 'telephone': '0759567890', 'permis': 'C567890'},
    ]
    
    created_count = 0
    
    for data in chauffeurs_data:
        # Vérifier si le chauffeur existe déjà par le numéro de permis
        if Chauffeur.objects.filter(numero_permis=data['permis']).exists():
            print(f"  - {data['prenom']} {data['nom']} (permis: {data['permis']}) - déjà existant")
            continue
        
        # Créer ou récupérer l'utilisateur
        email = f"{data['nom'].lower()}.{data['prenom'].lower()}@gestioncommerce.local"
        user, created = User.objects.get_or_create(
            username=f"{data['nom'].lower()}.{data['prenom'].lower()}",
            defaults={
                'first_name': data['prenom'],
                'last_name': data['nom'],
                'email': email,
                'telephone': data['telephone'],
            }
        )
        if created:
            user.set_password('password123')
            user.save()
            print(f"  - Utilisateur créé: {user.username}")
        
        # Créer le chauffeur
        date_expiration = timezone.now().date() + timedelta(days=365)
        
        chauffeur = Chauffeur.objects.create(
            user=user,
            numero_permis=data['permis'],
            categories_permis='B',
            date_expiration_permis=date_expiration,
            is_disponible=True
        )
        
        created_count += 1
        print(f"  - Chauffeur créé: {chauffeur.user.get_full_name()} (permis: {data['permis']})")
    
    print(f"\n✅ {created_count} chauffeur(s) créé(s) avec succès!")
    print(f"   Total chauffeurs dans la base: {Chauffeur.objects.count()}")

if __name__ == '__main__':
    print("=" * 50)
    print("CRÉATION DES CHUFFEURS DE TEST")
    print("=" * 50)
    create_chauffeurs()

