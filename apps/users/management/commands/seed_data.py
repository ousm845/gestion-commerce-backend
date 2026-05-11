"""
Management command pour créer les données initiales de démonstration
Usage: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()


class Command(BaseCommand):
    help = 'Initialise les données de démonstration'

    def handle(self, *args, **options):
        self.stdout.write('🌱 Initialisation des données...')

        # Créer l'admin
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@sylidigit.sn',
                password='Admin@2026',
                first_name='Administrateur',
                last_name='SyliDigit',
                role='admin'
            )
            self.stdout.write('✅ Admin créé: admin / Admin@2026')

        # Créer des utilisateurs de test
        test_users = [
            {'username': 'superviseur1', 'role': 'superviseur', 'first_name': 'Moussa', 'last_name': 'Diallo'},
            {'username': 'gestionnaire1', 'role': 'gestionnaire', 'first_name': 'Fatou', 'last_name': 'Sow'},
            {'username': 'caissier1', 'role': 'caissier', 'first_name': 'Ibrahima', 'last_name': 'Ba'},
            {'username': 'chauffeur1', 'role': 'chauffeur', 'first_name': 'Oumar', 'last_name': 'Diop'},
        ]

        for u in test_users:
            if not User.objects.filter(username=u['username']).exists():
                User.objects.create_user(
                    **u,
                    email=f"{u['username']}@sylidigit.sn",
                    password='Password@2026'
                )
                self.stdout.write(f"✅ Utilisateur créé: {u['username']} / Password@2026")

        # Créer zones et stocks
        from apps.zones.models import Zone
        from apps.stocks.models import Stock
        from apps.finance.models import Caisse, CompteOrangeMoney

        zones_data = [
            {'nom': 'Zone Dakar', 'description': 'Région de Dakar'},
            {'nom': 'Zone Thiès', 'description': 'Région de Thiès'},
            {'nom': 'Zone Saint-Louis', 'description': 'Région de Saint-Louis'},
        ]

        stocks_data = [
            {'nom': 'Dépôt Central Dakar', 'zone_index': 0, 'adresse': 'Rue 10, Dakar'},
            {'nom': 'Dépôt Parcelles', 'zone_index': 0, 'adresse': 'Parcelles Assainies, Dakar'},
            {'nom': 'Dépôt Thiès Centre', 'zone_index': 1, 'adresse': 'Centre-ville, Thiès'},
            {'nom': 'Dépôt Saint-Louis', 'zone_index': 2, 'adresse': 'Nord Foire, Saint-Louis'},
        ]

        zones = []
        for z_data in zones_data:
            zone, _ = Zone.objects.get_or_create(nom=z_data['nom'], defaults=z_data)
            zones.append(zone)
            self.stdout.write(f"✅ Zone: {zone.nom}")

        for s_data in stocks_data:
            zone_index = s_data.pop('zone_index')
            stock, created = Stock.objects.get_or_create(
                nom=s_data['nom'],
                defaults={**s_data, 'zone': zones[zone_index]}
            )
            if created:
                # Créer caisse et compte OM
                Caisse.objects.create(
                    stock=stock, 
                    nom='Caisse Principale', 
                    solde_especes=500000,
                    solde_orange_money=250000,
                    solde_wave=0,
                    solde_carte=0
                )
                CompteOrangeMoney.objects.create(
                    stock=stock, nom='Orange Money Principal',
                    numero=f"77{stock.id:06d}", solde=250000
                )
                self.stdout.write(f"✅ Stock: {stock.nom}")

        # Produits
        from apps.products.models import Categorie, Produit, Fournisseur, Client

        categories_data = ['Alimentaire', 'Électronique', 'Textile', 'Matériaux BTP', 'Agricole']
        categories = []
        for c_nom in categories_data:
            cat, _ = Categorie.objects.get_or_create(nom=c_nom)
            categories.append(cat)

        produits_data = [
            {'reference': 'RIZ-001', 'nom': 'Riz 25kg', 'categorie': categories[0], 'unite': 'sac', 'prix_achat': 15000, 'prix_vente': 18000},
            {'reference': 'HUI-001', 'nom': 'Huile Végétale 5L', 'categorie': categories[0], 'unite': 'u', 'prix_achat': 5000, 'prix_vente': 6500},
            {'reference': 'SUC-001', 'nom': 'Sucre 50kg', 'categorie': categories[0], 'unite': 'sac', 'prix_achat': 25000, 'prix_vente': 28000},
            {'reference': 'FER-001', 'nom': 'Fer à béton 12mm', 'categorie': categories[3], 'unite': 'u', 'prix_achat': 8000, 'prix_vente': 10000},
            {'reference': 'CIM-001', 'nom': 'Ciment Portland 50kg', 'categorie': categories[3], 'unite': 'sac', 'prix_achat': 6000, 'prix_vente': 7500},
        ]

        for p_data in produits_data:
            produit, created = Produit.objects.get_or_create(reference=p_data['reference'], defaults=p_data)
            if created:
                # Ajouter aux stocks
                from apps.stocks.models import StockProduit
                for stock in Stock.objects.all():
                    StockProduit.objects.create(
                        stock=stock, produit=produit,
                        quantite=100, quantite_minimale=10
                    )
                self.stdout.write(f"✅ Produit: {produit.nom}")

        # Fournisseurs
        fournisseurs_data = [
            {'nom': 'Grands Moulins de Dakar', 'telephone': '+221 33 800 00 00'},
            {'nom': 'Société Africaine de Raffinage', 'telephone': '+221 33 800 11 11'},
            {'nom': 'CIMAF Sénégal', 'telephone': '+221 33 800 22 22'},
        ]
        for f_data in fournisseurs_data:
            Fournisseur.objects.get_or_create(nom=f_data['nom'], defaults=f_data)

        # Clients
        clients_data = [
            {'nom': 'Supermarché Auchan Dakar', 'telephone': '33 867 00 00', 'plafond_credit': 2000000},
            {'nom': 'Commerce Général Diallo', 'telephone': '77 123 45 67', 'plafond_credit': 500000},
            {'nom': 'Construction BTP Sénégal', 'telephone': '33 823 00 00', 'plafond_credit': 5000000},
        ]
        for c_data in clients_data:
            Client.objects.get_or_create(nom=c_data['nom'], defaults=c_data)

        # Types de contrat
        from apps.finance.models import TypeContrat
        types_contrat_data = [
            {'nom': 'CDI', 'duree_essai_jours': 90, 'description': 'Contrat à Durée Indéterminée'},
            {'nom': 'CDD', 'duree_essai_jours': 7, 'description': 'Contrat à Durée Déterminée'},
            {'nom': 'CTT', 'duree_essai_jours': 0, 'description': 'Contrat de Travail Temporaire'},
            {'nom': 'Stage', 'duree_essai_jours': 0, 'description': 'Convention de Stage'},
            {'nom': 'Freelance', 'duree_essai_jours': 0, 'description': 'Prestataire de Services'},
        ]
        for tc_data in types_contrat_data:
            TypeContrat.objects.get_or_create(nom=tc_data['nom'], defaults=tc_data)
            self.stdout.write(f"✅ Type de contrat: {tc_data['nom']}")

        self.stdout.write(self.style.SUCCESS('\n🎉 Initialisation terminée avec succès!'))
        self.stdout.write('=' * 50)
        self.stdout.write('📋 IDENTIFIANTS:')
        self.stdout.write('   Admin: admin / Admin@2026')
        self.stdout.write('   Superviseur: superviseur1 / Password@2026')
        self.stdout.write('   Gestionnaire: gestionnaire1 / Password@2026')
        self.stdout.write('=' * 50)

