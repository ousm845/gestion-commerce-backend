from django.db import models


class Transfert(models.Model):
    class Statut(models.TextChoices):
        EN_ATTENTE = 'en_attente', 'En attente'
        CONFIRME = 'confirme', 'Confirmé'
        EN_TRANSIT = 'en_transit', 'En transit'
        RECU = 'recu', 'Reçu'
        ANNULE = 'annule', 'Annulé'

    numero = models.CharField(max_length=20, unique=True)
    stock_source = models.ForeignKey('stocks.Stock', on_delete=models.PROTECT, related_name='transferts_sortants')
    stock_destination = models.ForeignKey('stocks.Stock', on_delete=models.PROTECT, related_name='transferts_entrants')
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.EN_ATTENTE)
    date_transfert = models.DateField(auto_now_add=True)
    date_reception = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    cree_par = models.ForeignKey('users.User', on_delete=models.PROTECT, related_name='transferts_crees')
    confirme_par = models.ForeignKey('users.User', null=True, blank=True, on_delete=models.SET_NULL, related_name='transferts_confirmes')
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Transfert'
        verbose_name_plural = 'Transferts'
        ordering = ['-date_creation']

    def __str__(self):
        return f"Transfert {self.numero}: {self.stock_source.nom} → {self.stock_destination.nom}"

    def save(self, *args, **kwargs):
        if not self.numero:
            import datetime
            count = Transfert.objects.count() + 1
            self.numero = f"TR-{datetime.date.today().strftime('%Y%m')}-{count:04d}"
        super().save(*args, **kwargs)


class LigneTransfert(models.Model):
    transfert = models.ForeignKey(Transfert, on_delete=models.CASCADE, related_name='lignes')
    produit = models.ForeignKey('products.Produit', on_delete=models.PROTECT)
    quantite = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return f"{self.produit.nom} x{self.quantite}"
