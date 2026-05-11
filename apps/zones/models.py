from django.db import models


class Zone(models.Model):
    nom = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    responsable = models.ForeignKey(
        'users.User', null=True, blank=True,
        on_delete=models.SET_NULL, related_name='zones_gerees'
    )
    is_active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Zone'
        verbose_name_plural = 'Zones'
        ordering = ['nom']

    def __str__(self):
        return self.nom

    @property
    def nombre_stocks(self):
        return self.stocks.count()
