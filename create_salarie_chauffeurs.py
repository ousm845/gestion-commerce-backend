"""
Script mis à jour pour créer des Salarié/Chauffeurs (modèle Salarie avec role='chauffeur')
Usage: cd backend && python create_salarie_chauffeurs.py
"""

import os
import sys
import django
from datetime import timedelta
from django.utils import timezone
from django.contrib.auth import get_user_model

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from apps.finance.models import Salarie, TypeContrat
from apps.users.models import User

User = get_user_model()

def create_chauffeurs():
    chauffeurs_data = [
        {'username': 'jean.kouassi', 'nom': 'KOUASSI', 'prenom': 'Jean', 'telephone': '0759123456', 'permis': 'B123456', 'categories': 'B,C'},
        {'username': 'pierre.yao', 'nom': 'YAO', 'prenom': 'Pierre', 'telephone': '0759234567', 'permis': 'C234567', 'categories': 'C'},
        {'username': 'mamadou.traore', 'nom': 'TRAORE', 'prenom': 'Mamadou', 'telephone': '0759345678', 'permis': 'D345678', 'categories': 'D'},
        {'username': 'abdoulaye.kone', 'nom': 'KONE', 'prenom': 'Abdoulaye', 'telephone': '0759456789', 'permis': 'B456789', 'categories': 'B'},
        {'username': 'moussa.diallo', 'nom': 'DIALLO', 'prenom': 'Moussa', 'telephone': '0759567890', 'permis': 'C567890', 'categories': 'C'},
    ]
    
    type_contrat, _ = TypeContrat.objects.get_or_create(nom='CDI Chauffeur', defaults={'duree_essai_jours': 30})
    
    created = 0
    for data in chauffeurs_data:
        user, _ = User.objects.get_or_create(
            username=data['username'],
            defaults={
                'first_name': data['prenom'],
                'last_name': data['nom'],
                'email': f"{data['username']}@gestion.com",
                'telephone': data['telephone'],
            }
        )
        if not user.password:  # Si nouveau ou pas de mot de passe
            user.set_password('password123')
            user.save()
        
        salarie, created_s = Salarie.objects.get_or_create(
            user=user,
            defaults={
                'role': 'chauffeur',
                'statut': 'actif',
                'date_embauche': timezone.now().date(),
                'salaire_base': 150000,
                'numero_permis': data['permis'],
                'categories_permis': data['categories'],
                'date_expiration_permis': timezone.now().date() + timedelta(days=365),
                'is_disponible': True,
                'type_contrat': type_contrat,
            }
        )
        if created_s:
            created += 1
            print(f"✅ Créé: {salarie} (permis: {data['permis']})")
        else:
            # Update role if not chauffeur
            if salarie.role != 'chauffeur':
                salarie.role = 'chauffeur'
                salarie.statut = 'actif'
                salarie.is_disponible = True
                salarie.save()
                created += 1
                print(f"🔄 Mis à jour: {salarie}")
    
    print(f"\n🎉 {created} chauffeur(s) Salarie créé(s)/mis à jour!")
    print(f"Total Salarie chauffeurs actifs: {Salarie.objects.filter(role='chauffeur', statut='actif').count()}")

if __name__ == '__main__':
    print("🚛 Création Salarié/Chauffeurs...")
    create_chauffeurs()

