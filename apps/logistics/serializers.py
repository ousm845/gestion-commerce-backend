from rest_framework import serializers
from .models import Engin, Chauffeur, SortieEngin, Maintenance
from apps.finance.models import Salarie


class EnginSerializer(serializers.ModelSerializer):
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    stock_nom = serializers.CharField(source='stock_affecte.nom', read_only=True)

    class Meta:
        model = Engin
        fields = '__all__'
        read_only_fields = ['date_creation']


class ChauffeurSerializer(serializers.ModelSerializer):
    nom_complet = serializers.CharField(source='user.get_full_name', read_only=True)
    telephone = serializers.CharField(source='user.telephone', read_only=True)

    class Meta:
        model = Chauffeur
        fields = '__all__'


class SortieEnginSerializer(serializers.ModelSerializer):
    engin_immat = serializers.CharField(source='engin.immatriculation', read_only=True)
    chauffeur_nom = serializers.CharField(source='chauffeur.user.get_full_name', read_only=True)
    chauffeur_role = serializers.CharField(source='chauffeur.get_role_display', read_only=True)
    distance_parcourue = serializers.ReadOnlyField()
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    
    # Pour la création, utiliser le modèle Salarie (avec rôle chauffeur)
    chauffeur = serializers.PrimaryKeyRelatedField(
        queryset=Salarie.objects.filter(role='chauffeur').select_related('user'),
        required=True,
    )

    class Meta:
        model = SortieEngin
        fields = '__all__'
        read_only_fields = ['date_creation', 'cree_par']


class MaintenanceSerializer(serializers.ModelSerializer):
    engin_immat = serializers.CharField(source='engin.immatriculation', read_only=True)
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    cree_par_nom = serializers.CharField(source='cree_par.get_full_name', read_only=True)

    class Meta:
        model = Maintenance
        fields = '__all__'
        read_only_fields = ['date_creation', 'cree_par']
