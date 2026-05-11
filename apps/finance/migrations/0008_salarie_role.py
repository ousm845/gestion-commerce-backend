# Generated migration for adding role and related fields to Salarie

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('finance', '0007_remove_caisse_solde_alter_salarie_type_contrat'),
    ]

    operations = [
        # Add Role field
        migrations.AddField(
            model_name='salarie',
            name='role',
            field=models.CharField(
                choices=[
                    ('chauffeur', 'Chauffeur'),
                    ('caissier', 'Caissier'),
                    ('responsable', 'Responsable'),
                    ('vendeur', 'Vendeur'),
                    ('magasinier', 'Magasinier'),
                    ('secretaire', 'Secrétaire'),
                    ('directeur', 'Directeur'),
                    ('autre', 'Autre'),
                ],
                default='autre',
                max_length=20,
                verbose_name='Rôle'
            ),
        ),
        # Add chauffeur specific fields
        migrations.AddField(
            model_name='salarie',
            name='numero_permis',
            field=models.CharField(blank=True, max_length=50, verbose_name='Numéro de permis'),
        ),
        migrations.AddField(
            model_name='salarie',
            name='categories_permis',
            field=models.CharField(blank=True, max_length=20, verbose_name='Catégories de permis'),
        ),
        migrations.AddField(
            model_name='salarie',
            name='date_expiration_permis',
            field=models.DateField(blank=True, null=True, verbose_name='Expiration permis'),
        ),
        migrations.AddField(
            model_name='salarie',
            name='is_disponible',
            field=models.BooleanField(default=True, verbose_name='Disponible'),
        ),
        # Add caissier specific field
        migrations.AddField(
            model_name='salarie',
            name='numero_caisse',
            field=models.CharField(blank=True, max_length=50, verbose_name='Numéro de caisse'),
        ),
    ]

