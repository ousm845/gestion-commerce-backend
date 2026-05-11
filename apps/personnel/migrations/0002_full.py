# Migration vide - fusion des migrations 0001 et résolution du conflit
# Cette migration remplace les deux migrations précédentes

from django.conf import settings
from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ('personnel', '0001_initial'),
    ]

    operations = [
    ]

