#!/usr/bin/env python
"""
Script to create a Caisse for each Stock
"""
import os
import sys
import django

# Setup Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.stocks.models import Stock
from apps.finance.models import Caisse
from decimal import Decimal

def create_caisses_for_stocks():
    """Create a Caisse for each Stock that doesn't have one"""
    stocks = Stock.objects.all()
    created_count = 0
    
    for stock in stocks:
        # Check if stock already has an active Caisse
        existing_caisse = stock.caisses.filter(is_active=True).first()
        
        if existing_caisse:
            print(f"Stock '{stock.nom}' already has an active Caisse: {existing_caisse.nom}")
        else:
            # Create a new Caisse for this stock
            caisse = Caisse.objects.create(
                stock=stock,
                nom=f"Caisse {stock.nom}",
                is_active=True,
                solde_especes=Decimal('0'),
                solde_orange_money=Decimal('0'),
                solde_wave=Decimal('0'),
                solde_carte=Decimal('0')
            )
            print(f"Created Caisse '{caisse.nom}' for Stock '{stock.nom}' (Zone: {stock.zone.nom if stock.zone else 'N/A'})")
            created_count += 1
    
    print(f"\n=== Summary ===")
    print(f"Total Stocks: {stocks.count()}")
    print(f"Caisses created: {created_count}")

if __name__ == '__main__':
    create_caisses_for_stocks()

