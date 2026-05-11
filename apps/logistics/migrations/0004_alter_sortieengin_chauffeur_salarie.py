# Migration to change SortieEngin.chauffeur from Chauffeur to Salarie

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('logistics', '0003_alter_sortieengin_chauffeur'),
        ('finance', '0008_salarie_role'),
    ]

    operations = [
        # Change the foreign key from Chauffeur to Salarie
        migrations.AlterField(
            model_name='sortieengin',
            name='chauffeur',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name='sorties_engin',
                to='finance.salarie',
                verbose_name='Chauffeur/Salarie'
            ),
        ),
    ]

