import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from apps.finance.models import BulletinPaie, Salarie

print("=== Bulletins de paie ===")
bulletins = BulletinPaie.objects.all()
print(f"Nombre total: {bulletins.count()}")

for b in bulletins[:10]:
    salarie_nom = b.salarie.user.get_full_name() if b.salarie else "N/A"
    print(f"ID: {b.id} | Salarié: {salarie_nom} | Période: {b.periode_fin} | Net: {b.net_a_payer} | Statut: {b.statut}")

print("\n=== Salariés ===")
salaries = Salarie.objects.all()
print(f"Nombre total: {salaries.count()}")

for s in salaries[:5]:
    print(f"ID: {s.id} | Nom: {s.user.get_full_name()} | Salaire: {s.salaire_base}")

