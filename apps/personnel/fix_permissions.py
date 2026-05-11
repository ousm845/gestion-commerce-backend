from django.contrib.auth import get_user_model
from apps.finance.models import Salarie
User = get_user_model()

def create_hr_user():
    """Créer un user HR pour tester permissions"""
    user, created = User.objects.get_or_create(
        username='hr_test',
        defaults={
            'email': 'hr@test.com',
            'first_name': 'HR',
            'last_name': 'Test',
            'is_staff': True,
        }
    )
    if created:
        user.set_password('test123')
        user.save()
    
    salarie, created = Salarie.objects.get_or_create(
        user=user,
        defaults={
            'role': 'directeur',  # Plus proche de HR
            'date_embauche': '2024-01-01',
            'salaire_base': 500000,
            'statut': 'actif',
        }
    )
    print(f"User HR créé: {user.username} (role: {salarie.role})")
    print("Login: hr_test / test123")
    return user

if __name__ == '__main__':
    create_hr_user()

