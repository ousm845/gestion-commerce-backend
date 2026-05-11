from django.db import models
from django.conf import settings
from decimal import Decimal
from datetime import date


class Fonction(models.Model):
    """Fonctions/Postes du personnel"""
    nom = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    salaire_base = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    est_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Fonction'
        verbose_name_plural = 'Fonctions'
        ordering = ['nom']

    def __str__(self):
        return self.nom


class Presence(models.Model):
    """Pointage quotidien du personnel"""
    
    class StatutPresence(models.TextChoices):
        PRESENT = 'present', 'Présent'
        ABSENT = 'absent', 'Absent'
        RETARD = 'retard', 'Retard'
        CONGE = 'conge', 'Congé'
        MISSION = 'mission', 'Mission'

    salarie = models.ForeignKey(
        'finance.Salarie', 
        on_delete=models.CASCADE, 
        related_name='presences'
    )
    date = models.DateField()
    heure_arrivee = models.TimeField(null=True, blank=True)
    heure_depart = models.TimeField(null=True, blank=True)
    statut = models.CharField(
        max_length=20, 
        choices=StatutPresence.choices,
        default=StatutPresence.PRESENT
    )
    notes = models.TextField(blank=True)
    enregistre_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='presences_enregistrees'
    )
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Présence'
        verbose_name_plural = 'Présences'
        ordering = ['-date', 'salarie']
        unique_together = ['salarie', 'date']

    def __str__(self):
        return f"{self.salarie.user.get_full_name()} - {self.date} ({self.get_statut_display()})"

    @property
    def heures_travaillees(self):
        """Calcule les heures travaillées"""
        if self.heure_arrivee and self.heure_depart:
            from datetime import datetime, timedelta
            arrivee = datetime.combine(date.today(), self.heure_arrivee)
            depart = datetime.combine(date.today(), self.heure_depart)
            if depart < arrivee:
                depart += timedelta(days=1)
            delta = depart - arrivee
            return round(delta.seconds / 3600, 2)
        return 0


class Affectation(models.Model):
    """Affectation du personnel aux stocks/zones"""
    
    salarie = models.ForeignKey(
        'finance.Salarie',
        on_delete=models.CASCADE,
        related_name='affectations'
    )
    stock = models.ForeignKey(
        'stocks.Stock',
        on_delete=models.CASCADE,
        related_name='personnel_affecte',
        null=True,
        blank=True
    )
    zone = models.ForeignKey(
        'zones.Zone',
        on_delete=models.CASCADE,
        related_name='personnel_affecte',
        null=True,
        blank=True
    )
    fonction = models.ForeignKey(
        Fonction,
        on_delete=models.PROTECT,
        related_name='affectations'
    )
    date_debut = models.DateField()
    date_fin = models.DateField(null=True, blank=True)
    est_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    cree_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='affectations_creees'
    )
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Affectation'
        verbose_name_plural = 'Affectations'
        ordering = ['-date_debut']

    def __str__(self):
        return f"{self.salarie.user.get_full_name()} - {self.stock.nom if self.stock else self.zone.nom}"

    def save(self, *args, **kwargs):
        # Si une date de fin est définie, désactiver l'affectation
        if self.date_fin and self.date_fin < date.today():
            self.est_active = False
        super().save(*args, **kwargs)


class Conge(models.Model):
    """Gestion des congés"""
    
    class TypeConge(models.TextChoices):
        ANNUEL = 'annuel', 'Congé Annuel'
        MALADIE = 'maladie', 'Congé Maladie'
        MATERNITE = 'maternité', 'Congé Maternité'
        PATERNITE = 'paternité', 'Congé Paternité'
        SANS_SOLDE = 'sans_solde', 'Congé Sans Solde'
        AUTRE = 'autre', 'Autre'

    class StatutConge(models.TextChoices):
        EN_ATTENTE = 'en_attente', 'En Attente'
        APPROUVE = 'approuve', 'Approuvé'
        REJETE = 'rejete', 'Rejeté'
        PRIS = 'pris', 'Pris'

    salarie = models.ForeignKey(
        'finance.Salarie',
        on_delete=models.CASCADE,
        related_name='conges'
    )
    type_conge = models.CharField(
        max_length=20,
        choices=TypeConge.choices,
        default=TypeConge.ANNUEL
    )
    date_debut = models.DateField()
    date_fin = models.DateField()
    jours_ouvrables = models.IntegerField(default=0)
    statut = models.CharField(
        max_length=20,
        choices=StatutConge.choices,
        default=StatutConge.EN_ATTENTE
    )
    motif = models.TextField(blank=True)
    approouve_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='conges_approuves'
    )
    cree_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='conges_crees'
    )
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Congé'
        verbose_name_plural = 'Congés'
        ordering = ['-date_debut']

    def __str__(self):
        return f"{self.salarie.user.get_full_name()} - {self.date_debut} au {self.date_fin}"

    def save(self, *args, **kwargs):
        # Calculer les jours ouvrables
        if not self.jours_ouvrables:
            from datetime import timedelta
            delta = self.date_fin - self.date_debut
            self.jours_ouvrables = delta.days + 1
        super().save(*args, **kwargs)

