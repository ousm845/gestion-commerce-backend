from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = 'admin', 'Administrateur'
        SUPERVISEUR = 'superviseur', 'Superviseur'
        GESTIONNAIRE = 'gestionnaire', 'Gestionnaire de Stock'
        CAISSIER = 'caissier', 'Caissier'
        CHAUFFEUR = 'chauffeur', 'Chauffeur'
        MAINTENANCIER = 'maintenancier', 'Maintenancier'

    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.GESTIONNAIRE)
    telephone = models.CharField(max_length=20, blank=True)
    photo = models.ImageField(upload_to='users/', null=True, blank=True)
    stock_affecte = models.ForeignKey(
        'stocks.Stock', null=True, blank=True,
        on_delete=models.SET_NULL, related_name='gestionnaires'
    )
    is_active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['email']

    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'
        ordering = ['-date_creation']

    def __str__(self):
        return f"{self.get_full_name()} ({self.get_role_display()})"

    @property
    def is_admin(self):
        return self.role == self.Role.ADMIN

    @property
    def is_superviseur(self):
        return self.role == self.Role.SUPERVISEUR
