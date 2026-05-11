#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.transfers.models import Transfert

# Check transfer ID=1
t = Transfert.objects.filter(id=1).first()
if t:
    print(f"Transfer ID: {t.id}")
    print(f"Numero: {t.numero}")
    print(f"Statut: {t.statut}")
    print(f"Source: {t.stock_source.nom}")
    print(f"Destination: {t.stock_destination.nom}")
else:
    print("Transfer ID=1 not found")
    print("All transfers:", list(Transfert.objects.all().values('id', 'numero', 'statut')))

