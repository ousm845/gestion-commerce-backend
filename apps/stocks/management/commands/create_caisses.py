from django.core.management.base import BaseCommand
from decimal import Decimal
from apps.stocks.models import Stock
from apps.finance.models import Caisse


class Command(BaseCommand):
    help = 'Create a Caisse for each Stock that does not have one'

    def handle(self, *args, **options):
        stocks = Stock.objects.all()
        created_count = 0
        
        for stock in stocks:
            # Check if stock already has an active Caisse
            existing_caisse = stock.caisses.filter(is_active=True).first()
            
            if existing_caisse:
                self.stdout.write(
                    self.style.WARNING(f"Stock '{stock.nom}' already has an active Caisse: {existing_caisse.nom}")
                )
            else:
                # Create a new Caisse for this stock
                caisse = Caisse.objects.create(
                    stock=stock,
                    nom=f'Caisse {stock.nom}',
                    is_active=True,
                    solde_especes=Decimal('0'),
                    solde_orange_money=Decimal('0'),
                    solde_wave=Decimal('0'),
                    solde_carte=Decimal('0')
                )
                self.stdout.write(
                    self.style.SUCCESS(f"Created Caisse '{caisse.nom}' for Stock '{stock.nom}' (Zone: {stock.zone.nom if stock.zone else 'N/A'})")
                )
                created_count += 1
        
        self.stdout.write(self.style.SUCCESS(f'\n=== Summary ==='))
        self.stdout.write(self.style.SUCCESS(f'Total Stocks: {stocks.count()}'))
        self.stdout.write(self.style.SUCCESS(f'Caisses created: {created_count}'))

