#!/usr/bin/env python
"""Script to create an employee and pay their salary for the current month"""
import os
import sys
import django
from datetime import datetime, date
from decimal import Decimal

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(__file__))
django.setup()

from apps.users.models import User
from apps.finance.models import Salarie, TypeContrat, BulletinPaie, Caisse


def create_employee_and_pay():
    print("=" * 60)
    print("CREATION D'UN EMPLOYE ET PAIEMENT DU SALAIRE")
    print("=" * 60)
    
    # Get or create a test user
    username = "jean_dupont"
    user = User.objects.filter(username=username).first()
    
    if not user:
        user = User.objects.create_user(
            username=username,
            first_name="Jean",
            last_name="Dupont",
            email="jean.dupont@example.com",
            telephone="+237612345678",
            password="password123",
            role="vendeur",
            is_active=True
        )
        print(f"✓ Utilisateur cree: {user.username} (ID: {user.id})")
    else:
        print(f"✓ Utilisateur existant trouve: {user.username} (ID: {user.id})")
    
    # Get or create a type contrat
    type_contrat = TypeContrat.objects.filter(nom="CDI").first()
    if not type_contrat:
        type_contrat = TypeContrat.create(
            nom="CDI",
            duree_essai_jours=90,
            description="Contrat a Duree Indeterminee"
        )
        print(f"✓ Type contrat cree: {type_contrat.nom}")
    else:
        print(f"✓ Type contrat existant: {type_contrat.nom}")
    
    # Get or create a salary record (Salarie)
    salarie = Salarie.objects.filter(user=user).first()
    
    if not salarie:
        salarie = Salarie.objects.create(
            user=user,
            type_contrat=type_contrat,
            date_embauche=datetime.now().date(),
            salaire_base=Decimal("150000.00"),  # 150,000 XAF per month
            statut=Salarie.Statut.ACTIF,
            numero_cnps="CNPS123456",
            numero_carte_identite="CI123456789"
        )
        print(f"✓ Salarie cree: {salarie.user.get_full_name()}")
        print(f"  - Salaire de base: {salarie.salaire_base} XAF")
    else:
        print(f"✓ Salarie existant: {salarie.user.get_full_name()}")
        print(f"  - Salaire de base: {salarie.salaire_base} XAF")
    
    # Create a pay slip (BulletinPaie) for the current month
    today = datetime.now().date()
    # First day of current month
    current_month_start = today.replace(day=1)
    # Last day of current month (simple approach)
    if today.month == 12:
        current_month_end = today.replace(month=12, day=31)
    else:
        current_month_end = today.replace(month=today.month + 1, day=1)
        import calendar
        current_month_end = current_month_end.replace(day=calendar.monthrange(today.year, today.month)[1])
    
    # Check if bulletin already exists for this period
    existing_bulletin = BulletinPaie.objects.filter(
        salarie=salarie,
        periode_debut__year=current_month_start.year,
        periode_debut__month=current_month_start.month
    ).first()
    
    if existing_bulletin:
        print(f"\n⚠ Bulletin de paie deja existant pour {current_month_start.strftime('%B %Y')}")
    else:
        # Get a default payment source (caisse)
        caisse = Caisse.objects.first()
        
        if not caisse:
            print("\n⚠ Aucune caisse trouvee. Creation d'une caisse par defaut...")
            from apps.stocks.models import Stock
            stock = Stock.objects.first()
            if stock:
                caisse = Caisse.objects.create(
                    nom="Caisse principale",
                    stock=stock
                )
            else:
                print("⚠ Aucun stock trouve. Le bulletin sera cree sans source de paiement.")
                caisse = None
        
        # Calculate salary components
        salaire_brut = salarie.salaire_base
        cnps_employee = round(salaire_brut * Decimal("0.04"), 2)  # 4% CNSS employee
        impots_salaire = round((salaire_brut - cnps_employee) * Decimal("0.10"), 2)  # 10% IRPP estimate
        net_a_payer = salaire_brut - cnps_employee - impots_salaire
        
        bulletin = BulletinPaie.objects.create(
            salarie=salarie,
            periode_debut=current_month_start,
            periode_fin=current_month_end,
            salaire_brut=salaire_brut,
            heures_supplementaires=0,
            taux_heure_sup=Decimal("0.00"),
            prime=Decimal("0.00"),
            prime_anciennete=Decimal("0.00"),
            indemnite_transport=Decimal("0.00"),
            indemnite_logement=Decimal("0.00"),
            cnps_employee=cnps_employee,
            impots_salaire=impots_salaire,
            autres_retenues=Decimal("0.00"),
            net_a_payer=net_a_payer,
            statut=BulletinPaie.Statut.PAYE,
            date_paie=datetime.now().date(),
            source_paiement=caisse,
            notes=f"Bulletin de paie genere automatiquement pour {current_month_start.strftime('%B %Y')}"
        )
        
        print(f"\n✓ Bulletin de paie cree pour {current_month_start.strftime('%B %Y')}")
        print(f"  - Salaire brut: {bulletin.salaire_brut} XAF")
        print(f"  - CNSS employe: {bulletin.cnps_employee} XAF")
        print(f"  - Impots: {bulletin.impots_salaire} XAF")
        print(f"  - Net a payer: {bulletin.net_a_payer} XAF")
        print(f"  - Statut: {bulletin.get_statut_display()}")
    
    print("\n" + "=" * 60)
    print("RESUME")
    print("=" * 60)
    print(f"Employe: {salarie.user.get_full_name()}")
    print(f"Email: {salarie.user.email}")
    print(f"Role: {salarie.user.role}")
    print(f"Salaire de base: {salarie.salaire_base} XAF/mois")
    print(f"Type de contrat: {salarie.type_contrat.nom if salarie.type_contrat else 'Non defini'}")
    print(f"Date d'embauche: {salarie.date_embauche}")
    
    # List all bulletins for this employee
    bulletins = BulletinPaie.objects.filter(salarie=salarie).order_by('-periode_debut')
    print(f"\nBulletins de paie ({bulletins.count()} total):")
    for b in bulletins:
        print(f"  - {b.periode_debut.strftime('%B %Y')}: {b.net_a_payer} XAF (statut: {b.get_statut_display()})")
    
    print("\n✓ Operation terminee avec succes!")


if __name__ == "__main__":
    create_employee_and_pay()
