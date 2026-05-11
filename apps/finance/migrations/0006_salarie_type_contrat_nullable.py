# Generated migration to make type_contrat nullable
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('finance', '0005_caisse_soldes'),
    ]

    operations = [
        migrations.AlterField(
            model_name='salarie',
            name='type_contrat',
            field=models.ForeignKey(
                null=True, 
                blank=True,
                on_delete=django.db.models.deletion.SET_NULL, 
                to='finance.typecontrat'
            ),
        ),
    ]

