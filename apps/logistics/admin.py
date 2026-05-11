from django.contrib import admin
from .models import Engin, Chauffeur, SortieEngin, Maintenance

@admin.register(Engin)
class EnginAdmin(admin.ModelAdmin):
    list_display = ['immatriculation', 'marque', 'modele', 'type', 'statut', 'kilometrage']
    list_filter = ['statut', 'type']
    search_fields = ['immatriculation', 'marque', 'modele']

@admin.register(Chauffeur)
class ChauffeurAdmin(admin.ModelAdmin):
    list_display = ['user', 'numero_permis', 'categories_permis', 'date_expiration_permis', 'is_disponible']
    list_filter = ['is_disponible', 'categories_permis']
    search_fields = ['user__first_name', 'user__last_name', 'numero_permis']

@admin.register(SortieEngin)
class SortieEnginAdmin(admin.ModelAdmin):
    list_display = ['engin', 'chauffeur', 'destination', 'date_depart', 'statut']
    list_filter = ['statut']
    search_fields = ['destination', 'motif']

@admin.register(Maintenance)
class MaintenanceAdmin(admin.ModelAdmin):
    list_display = ['engin', 'type', 'statut', 'prestataire', 'cout', 'date_planifiee']
    list_filter = ['statut', 'type']
    search_fields = ['description', 'prestataire']

