from django.db import models


class Categorie(models.Model):
    nom = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Catégorie'
        verbose_name_plural = 'Catégories'
        ordering = ['nom']

    def __str__(self):
        return self.nom


class Produit(models.Model):
    class Unite(models.TextChoices):
        KG = 'kg', 'Kilogramme'
        LITRE = 'l', 'Litre'
        UNITE = 'u', 'Unité'
        TONNE = 't', 'Tonne'
        SAC = 'sac', 'Sac'
        CAISSE = 'caisse', 'Caisse'
        METRE = 'm', 'Mètre'

    reference = models.CharField(max_length=50, unique=True)
    nom = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    categorie = models.ForeignKey(
        Categorie, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='produits'
    )
    unite = models.CharField(max_length=10, choices=Unite.choices, default=Unite.UNITE)
    prix_achat = models.DecimalField(max_digits=12, decimal_places=2)
    prix_vente = models.DecimalField(max_digits=12, decimal_places=2)
    tva = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Taux TVA en %")
    photo = models.ImageField(upload_to='produits/', null=True, blank=True)
    is_active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Produit'
        verbose_name_plural = 'Produits'
        ordering = ['nom']

    def __str__(self):
        return f"{self.reference} - {self.nom}"

    @property
    def marge_beneficiaire(self):
        if self.prix_achat > 0:
            return ((self.prix_vente - self.prix_achat) / self.prix_achat) * 100
        return 0

    @property
    def prix_vente_ttc(self):
        return self.prix_vente * (1 + self.tva / 100)


class Fournisseur(models.Model):
    nom = models.CharField(max_length=200)
    contact = models.CharField(max_length=100, blank=True)
    telephone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    adresse = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Fournisseur'
        verbose_name_plural = 'Fournisseurs'
        ordering = ['nom']

    def __str__(self):
        return self.nom


class Client(models.Model):
    nom = models.CharField(max_length=200)
    contact = models.CharField(max_length=100, blank=True)
    telephone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    adresse = models.TextField(blank=True)
    solde_credit = models.DecimalField(max_digits=12, decimal_places=2, default=0,
                                       help_text="Montant dû par le client")
    plafond_credit = models.DecimalField(max_digits=12, decimal_places=2, default=0,
                                         help_text="0 = pas de limite")
    is_active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Client'
        verbose_name_plural = 'Clients'
        ordering = ['nom']

    def __str__(self):
        return self.nom
