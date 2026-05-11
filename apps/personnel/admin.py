from django.contrib import admin
from .models import Fonction, Presence, Affectation, Conge


@admin.register(Fonction)
class FonctionAdmin(admin.ModelAdmin):
    list_display = ['nom', 'salaire_base', 'est_active']
    list_filter = ['est_active']
    search_fields = ['nom']


@admin.register(Presence)
class PresenceAdmin(admin.ModelAdmin):
    list_display = ['salarie', 'date', 'heure_arrivee', 'heure_depart', 'statut']
    list_filter = ['date', 'statut']
    search_fields = ['salarie__user__first_name', 'salarie__user__last_name']
    date_hierarchy = 'date'


@admin.register(Affectation)
class AffectationAdmin(admin.ModelAdmin):
    list_display = ['salarie', 'stock', 'zone', 'fonction', 'date_debut', 'est_active']
    list_filter = ['est_active', 'fonction', 'stock', 'zone']
    search_fields = ['salarie__user__first_name', 'salarie__user__last_name']


@admin.register(Conge)
class CongeAdmin(admin.ModelAdmin):
    list_display = ['salarie', 'type_conge', 'date_debut', 'date_fin', 'statut']
    list_filter = ['statut', 'type_conge']
    search_fields = ['salarie__user__first_name', 'salarie__user__last_name']
    date_hierarchy = 'date_debut'

