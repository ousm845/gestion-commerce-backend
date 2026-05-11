from django.db import models
from django.core.exceptions import ValidationError
from django.db.models.signals import post_save
from django.dispatch import receiver
from decimal import Decimal


class Stock(models.Model):
    nom = models.CharField(max_length=100)
    zone = models.ForeignKey('zones.Zone', on_delete=models.CASCADE, related_name='stocks')
    adresse = models.CharField(max_length=255, blank=True)
    telephone = models.CharField(max_length=20, blank=True)
    is_active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Stock (Dépôt)'
        verbose_name_plural = 'Stocks (Dépôts)'
        ordering = ['zone', 'nom']

    def __str__(self):
        return f"{self.nom} ({self.zone.nom})"

    @property
    def solde_caisse(self):
        caisse = self.caisses.filter(is_active=True).first()
        return caisse.solde if caisse else Decimal('0')

    @property
    def solde_orange_money(self):
        om = self.comptes_orange_money.filter(is_active=True).first()
        return om.solde if om else Decimal('0')

    def get_produits_stock(self):
        """Retourne tous les produits avec leurs quantités dans ce stock"""
        return self.stock_produits.filter(quantite__gt=0).select_related('produit')

    def get_produit_quantite(self, produit_id):
        """Retourne la quantité d'un produit spécifique dans ce stock"""
        stock_produit = self.stock_produits.filter(produit_id=produit_id).first()
        return stock_produit.quantite if stock_produit else Decimal('0')

    def is_produit_available(self, produit_id, quantite_demandee):
        """Vérifie si un produit est disponible en quantité suffisante"""
        quantite_disponible = self.get_produit_quantite(produit_id)
        return quantite_disponible >= quantite_demandee

    def get_produits_en_rupture(self):
        """Retourne les produits en rupture de stock"""
        return self.stock_produits.filter(quantite=0)

    def get_produits_alerte(self):
        """Retourne les produits avec alerte de stock bas"""
        return self.stock_produits.filter(
            quantite__lte=models.F('quantite_minimale'),
            quantite_minimale__gt=0
        )


@receiver(post_save, sender=Stock)
def create_caisse_for_stock(sender, instance, created, **kwargs):
    """Automatically create a Caisse when a Stock is created"""
    if created:
        from apps.finance.models import Caisse
        # Check if there's already an active caisse
        if not instance.caisses.filter(is_active=True).exists():
            Caisse.objects.create(
                stock=instance,
                nom='Caisse Principale',
                is_active=True,
                solde_especes=Decimal('0'),
                solde_orange_money=Decimal('0'),
                solde_wave=Decimal('0'),
                solde_carte=Decimal('0')
            )


class StockProduit(models.Model):
    """Quantité d'un produit dans un stock"""
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='stock_produits')
    produit = models.ForeignKey('products.Produit', on_delete=models.CASCADE, related_name='stock_produits')
    quantite = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    quantite_minimale = models.DecimalField(max_digits=12, decimal_places=2, default=0,
                                            help_text="Alerte quand stock < minimum")
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['stock', 'produit']
        verbose_name = 'Stock Produit'
        verbose_name_plural = 'Stocks Produits'

    def __str__(self):
        return f"{self.produit.nom} - {self.stock.nom}: {self.quantite}"

    @property
    def alerte_stock_bas(self):
        return self.quantite <= self.quantite_minimale and self.quantite_minimale > 0

    @property
    def valeur_stock(self):
        return self.quantite * self.produit.prix_achat
    
    @property
    def est_en_rupture(self):
        """Retourne True si le produit est en rupture de stock"""
        return self.quantite <= 0
    
    @property
    def statut_stock(self):
        """Retourne le statut du stock: 'rupture', 'alerte', 'ok'"""
        if self.quantite <= 0:
            return 'rupture'
        elif self.quantite <= self.quantite_minimale and self.quantite_minimale > 0:
            return 'alerte'
        return 'ok'
