from django.db import models
from decimal import Decimal


class Vente(models.Model):
    class Statut(models.TextChoices):
        PAYE = 'paye', 'Payé'
        PARTIEL = 'partiel', 'Paiement Partiel'
        CREDIT = 'credit', 'Crédit'
        ANNULE = 'annule', 'Annulé'

    class ModePaiement(models.TextChoices):
        ESPECE = 'espece', 'Espèce'
        ORANGE_MONEY = 'orange_money', 'Orange Money'
        WAVE = 'wave', 'Wave'
        CARTE = 'carte', 'Carte'
        MIXTE = 'mixte', 'Mixte'

    numero = models.CharField(max_length=20, unique=True)
    client = models.ForeignKey('products.Client', on_delete=models.PROTECT, related_name='ventes')
    stock = models.ForeignKey('stocks.Stock', on_delete=models.PROTECT, related_name='ventes')
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.CREDIT)
    mode_paiement = models.CharField(max_length=20, choices=ModePaiement.choices, null=True, blank=True)
    montant_total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    montant_paye = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    notes = models.TextField(blank=True)
    cree_par = models.ForeignKey('users.User', on_delete=models.PROTECT, related_name='ventes_creees')
    date_vente = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Vente'
        verbose_name_plural = 'Ventes'
        ordering = ['-date_vente']

    def __str__(self):
        return f"Vente {self.numero} - {self.client.nom}"

    @property
    def montant_restant(self):
        return self.montant_total - self.montant_paye

    def save(self, *args, **kwargs):
        if not self.numero:
            import datetime
            count = Vente.objects.count() + 1
            self.numero = f"VT-{datetime.date.today().strftime('%Y%m')}-{count:04d}"
        # Auto statut
        if self.montant_paye >= self.montant_total:
            self.statut = self.Statut.PAYE
        elif self.montant_paye > 0:
            self.statut = self.Statut.PARTIEL
        else:
            self.statut = self.Statut.CREDIT
        super().save(*args, **kwargs)


class LigneVente(models.Model):
    vente = models.ForeignKey(Vente, on_delete=models.CASCADE, related_name='lignes')
    produit = models.ForeignKey('products.Produit', on_delete=models.PROTECT)
    quantite = models.DecimalField(max_digits=12, decimal_places=2)
    prix_unitaire = models.DecimalField(max_digits=12, decimal_places=2)
    remise = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="% remise")

    class Meta:
        verbose_name = 'Ligne de Vente'
        verbose_name_plural = 'Lignes de Vente'

    def __str__(self):
        return f"{self.produit.nom} x{self.quantite}"

    @property
    def montant_brut(self):
        return self.quantite * self.prix_unitaire

    @property
    def montant_net(self):
        return self.montant_brut * (1 - self.remise / 100)


class Facture(models.Model):
    vente = models.OneToOneField(Vente, on_delete=models.CASCADE, related_name='facture')
    numero_facture = models.CharField(max_length=20, unique=True)
    date_facture = models.DateTimeField(auto_now_add=True)
    client_nom = models.CharField(max_length=200)
    client_adresse = models.TextField(blank=True)
    client_telephone = models.CharField(max_length=20, blank=True)
    client_nif = models.CharField(max_length=50, blank=True, help_text="Numéro d'Identification Fiscale")
    client_stat = models.CharField(max_length=50, blank=True, help_text="Statistique")
    
    # Totaux
    sous_total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_remise = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_taxe = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    montant_total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Montant payé
    montant_paye = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    montant_restant = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Statut
    class StatutFacture(models.TextChoices):
        PROFORMA = 'proforma', 'Proforma'
        REGLEE = 'reglee', 'Réglée'
        PARTIEL = 'partiel', 'Partiellement Réglée'
        ANNULEE = 'annulee', 'Annulée'
    
    statut = models.CharField(max_length=20, choices=StatutFacture.choices, default=StatutFacture.PROFORMA)
    notes = models.TextField(blank=True)
    
    class Meta:
        verbose_name = 'Facture'
        verbose_name_plural = 'Factures'
        ordering = ['-date_facture']

    def __str__(self):
        return f"Facture {self.numero_facture} - {self.client_nom}"

    def save(self, *args, **kwargs):
        if not self.numero_facture:
            import datetime
            count = Facture.objects.count() + 1
            self.numero_facture = f"FA-{datetime.date.today().strftime('%Y%m')}-{count:04d}"
        
        # Calculer les totaux depuis les lignes de vente
        self.sous_total = sum(l.montant_brut for l in self.vente.lignes.all())
        self.total_remise = sum(l.montant_brut - l.montant_net for l in self.vente.lignes.all())
        
        # Utiliser les valeurs de la vente
        self.montant_total = self.vente.montant_total
        self.montant_paye = self.vente.montant_paye
        self.montant_restant = self.vente.montant_restant
        
        # Mettre à jour le statut
        if self.montant_paye >= self.montant_total:
            self.statut = self.StatutFacture.REGLEE
        elif self.montant_paye > 0:
            self.statut = self.StatutFacture.PARTIEL
        else:
            self.statut = self.StatutFacture.PROFORMA
        
        # Informations client
        self.client_nom = self.vente.client.nom
        self.client_adresse = self.vente.client.adresse or ''
        self.client_telephone = self.vente.client.telephone or ''
        
        super().save(*args, **kwargs)


class LigneFacture(models.Model):
    facture = models.ForeignKey(Facture, on_delete=models.CASCADE, related_name='lignes')
    produit_nom = models.CharField(max_length=200)
    produit_reference = models.CharField(max_length=100, blank=True)
    quantite = models.DecimalField(max_digits=12, decimal_places=2)
    unite = models.CharField(max_length=20, blank=True)
    prix_unitaire = models.DecimalField(max_digits=12, decimal_places=2)
    remise = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    montant_brut = models.DecimalField(max_digits=12, decimal_places=2)
    montant_net = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        verbose_name = 'Ligne de Facture'
        verbose_name_plural = 'Lignes de Facture'

    def __str__(self):
        return f"{self.produit_nom} x{self.quantite}"
