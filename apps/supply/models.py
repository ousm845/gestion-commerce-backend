from django.db import models
from decimal import Decimal


class CommandeFournisseur(models.Model):
    class Statut(models.TextChoices):
        BROUILLON = 'brouillon', 'Brouillon'
        VALIDEE = 'validee', 'Validée'
        EN_COURS = 'en_cours', 'En cours de livraison'
        RECUE = 'recue', 'Reçue'
        ANNULEE = 'annulee', 'Annulée'

    numero = models.CharField(max_length=20, unique=True)
    fournisseur = models.ForeignKey('products.Fournisseur', on_delete=models.PROTECT, related_name='commandes')
    stock_destination = models.ForeignKey('stocks.Stock', on_delete=models.PROTECT, related_name='commandes_fournisseurs')
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.BROUILLON)
    date_commande = models.DateField(auto_now_add=True)
    date_livraison_prevue = models.DateField(null=True, blank=True)
    date_reception = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    cree_par = models.ForeignKey('users.User', on_delete=models.PROTECT, related_name='commandes_creees')
    valide_par = models.ForeignKey('users.User', null=True, blank=True, on_delete=models.SET_NULL, related_name='commandes_validees')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Commande Fournisseur'
        verbose_name_plural = 'Commandes Fournisseurs'
        ordering = ['-date_creation']

    def __str__(self):
        return f"Commande {self.numero} - {self.fournisseur.nom}"

    @property
    def montant_total(self):
        """Montant basé sur les quantités commandées (pour paiement)"""
        return sum(ligne.montant_commande for ligne in self.lignes.all())

    @property
    def montant_recu(self):
        """Montant basé sur les quantités reçues"""
        return sum(ligne.montant_total for ligne in self.lignes.all())

    def save(self, *args, **kwargs):
        if not self.numero:
            import datetime
            count = CommandeFournisseur.objects.count() + 1
            self.numero = f"CF-{datetime.date.today().strftime('%Y%m')}-{count:04d}"
        super().save(*args, **kwargs)


class LigneCommande(models.Model):
    commande = models.ForeignKey(CommandeFournisseur, on_delete=models.CASCADE, related_name='lignes')
    produit = models.ForeignKey('products.Produit', on_delete=models.PROTECT)
    quantite_commandee = models.DecimalField(max_digits=12, decimal_places=2)
    quantite_recue = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    prix_unitaire = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        verbose_name = 'Ligne de Commande'
        verbose_name_plural = 'Lignes de Commande'

    def __str__(self):
        return f"{self.produit.nom} x{self.quantite_commandee}"

    @property
    def montant_total(self):
        return self.quantite_recue * self.prix_unitaire

    @property
    def montant_commande(self):
        return self.quantite_commandee * self.prix_unitaire

    @property
    def est_completement_recu(self):
        return self.quantite_recue >= self.quantite_commandee
