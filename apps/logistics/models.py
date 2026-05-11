from django.db import models


class Engin(models.Model):
    class Type(models.TextChoices):
        CAMION = 'camion', 'Camion'
        VOITURE = 'voiture', 'Voiture'
        MOTO = 'moto', 'Moto'
        TRACTEUR = 'tracteur', 'Tracteur'
        AUTRE = 'autre', 'Autre'

    class Statut(models.TextChoices):
        DISPONIBLE = 'disponible', 'Disponible'
        EN_SERVICE = 'en_service', 'En service'
        EN_PANNE = 'en_panne', 'En panne'
        EN_MAINTENANCE = 'maintenance', 'En maintenance'
        HORS_SERVICE = 'hors_service', 'Hors service'

    immatriculation = models.CharField(max_length=20, unique=True)
    marque = models.CharField(max_length=100)
    modele = models.CharField(max_length=100)
    type = models.CharField(max_length=20, choices=Type.choices, default=Type.CAMION)
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.DISPONIBLE)
    annee = models.IntegerField(null=True, blank=True)
    kilometrage = models.IntegerField(default=0)
    stock_affecte = models.ForeignKey('stocks.Stock', null=True, blank=True, on_delete=models.SET_NULL, related_name='engins')
    photo = models.ImageField(upload_to='engins/', null=True, blank=True)
    date_acquisition = models.DateField(null=True, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Engin'
        verbose_name_plural = 'Engins'
        ordering = ['immatriculation']

    def __str__(self):
        return f"{self.immatriculation} - {self.marque} {self.modele}"


class Chauffeur(models.Model):
    user = models.OneToOneField('users.User', on_delete=models.CASCADE, related_name='profil_chauffeur')
    numero_permis = models.CharField(max_length=50, unique=True)
    categories_permis = models.CharField(max_length=20, help_text="Ex: B, C, D")
    date_expiration_permis = models.DateField()
    is_disponible = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Chauffeur'
        verbose_name_plural = 'Chauffeurs'

    def __str__(self):
        return f"Chauffeur {self.user.get_full_name()}"


class SortieEngin(models.Model):
    class Statut(models.TextChoices):
        EN_COURS = 'en_cours', 'En cours'
        TERMINEE = 'terminee', 'Terminée'
        ANNULEE = 'annulee', 'Annulée'

    engin = models.ForeignKey(Engin, on_delete=models.PROTECT, related_name='sorties')
    # Utilise maintenant Salarie directement (qui peut avoir le rôle chauffeur)
    chauffeur = models.ForeignKey('finance.Salarie', on_delete=models.PROTECT, related_name='sorties_engin')
    destination = models.CharField(max_length=200)
    motif = models.TextField(blank=True)
    date_depart = models.DateTimeField()
    date_retour_prevue = models.DateTimeField(null=True, blank=True)
    date_retour_reelle = models.DateTimeField(null=True, blank=True)
    kilometrage_depart = models.IntegerField(default=0)
    kilometrage_retour = models.IntegerField(null=True, blank=True)
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.EN_COURS)
    notes = models.TextField(blank=True)
    cree_par = models.ForeignKey('users.User', on_delete=models.PROTECT, related_name='sorties_creees')
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Sortie Engin'
        verbose_name_plural = 'Sorties Engins'
        ordering = ['-date_depart']

    def __str__(self):
        return f"{self.engin.immatriculation} → {self.destination}"

    @property
    def distance_parcourue(self):
        try:
            if self.kilometrage_retour is not None:
                return int(self.kilometrage_retour) - int(self.kilometrage_depart)
        except (ValueError, TypeError):
            pass
        return None


class Maintenance(models.Model):
    class Type(models.TextChoices):
        PREVENTIVE = 'preventive', 'Préventive'
        CORRECTIVE = 'corrective', 'Corrective'
        URGENTE = 'urgente', 'Urgente'

    class Statut(models.TextChoices):
        PLANIFIEE = 'planifiee', 'Planifiée'
        EN_COURS = 'en_cours', 'En cours'
        TERMINEE = 'terminee', 'Terminée'
        ANNULEE = 'annulee', 'Annulée'

    engin = models.ForeignKey(Engin, on_delete=models.PROTECT, related_name='maintenances')
    type = models.CharField(max_length=20, choices=Type.choices)
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.PLANIFIEE)
    description = models.TextField()
    prestataire = models.CharField(max_length=200, blank=True)
    cout = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    date_planifiee = models.DateField()
    date_debut = models.DateTimeField(null=True, blank=True)
    date_fin = models.DateTimeField(null=True, blank=True)
    pieces_changees = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    cree_par = models.ForeignKey('users.User', on_delete=models.PROTECT, related_name='maintenances_creees')
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Maintenance'
        verbose_name_plural = 'Maintenances'
        ordering = ['-date_planifiee']

    def __str__(self):
        return f"Maintenance {self.get_type_display()} - {self.engin.immatriculation}"
