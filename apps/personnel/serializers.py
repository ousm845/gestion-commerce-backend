from rest_framework import serializers
from django.utils import timezone
from datetime import date
from .models import Fonction, Presence, Affectation, Conge
from apps.finance.models import Salarie, TypeContrat


class FonctionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Fonction
        fields = '__all__'


class PersonnelSerializer(serializers.ModelSerializer):
    """Serializer pour le personnel (utilise Salarie de finance)"""
    nom = serializers.CharField(source='user.last_name')
    prenom = serializers.CharField(source='user.first_name')
    email = serializers.EmailField(source='user.email')
    telephone = serializers.CharField(source='user.telephone')
    full_name = serializers.SerializerMethodField()
    type_contrat_nom = serializers.CharField(source='type_contrat.nom', read_only=True)
    
    class Meta:
        model = Salarie
        fields = [
            'id', 'nom', 'prenom', 'full_name', 'email', 'telephone',
            'date_embauche', 'salaire_base', 'type_contrat', 'type_contrat_nom',
            'statut', 'numero_cnps', 'numero_carte_identite'
        ]
    
    def get_full_name(self, obj):
        return obj.user.get_full_name() if obj.user else ''


class PresenceSerializer(serializers.ModelSerializer):
    salarie_nom = serializers.SerializerMethodField()
    salarie_details = PersonnelSerializer(source='salarie', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    heures_travaillees = serializers.ReadOnlyField()
    
    class Meta:
        model = Presence
        fields = '__all__'
        read_only_fields = ['enregistre_par', 'date_creation']
    
    def get_salarie_nom(self, obj):
        return obj.salarie.user.get_full_name()
    
    def create(self, validated_data):
        validated_data['enregistre_par'] = self.context['request'].user
        return super().create(validated_data)


class PresenceCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Presence
        fields = ['salarie', 'date', 'heure_arrivee', 'heure_depart', 'statut', 'notes']
    
    def validate(self, attrs):
        date = attrs.get('date')
        heure_arrivee = attrs.get('heure_arrivee')
        heure_depart = attrs.get('heure_depart')
        
        # Heures max 12h/jour
        if heure_arrivee and heure_depart:
            from datetime import datetime, timedelta
            arrivee = datetime.combine(date, heure_arrivee)
            depart = datetime.combine(date, heure_depart)
            if depart < arrivee:
                depart += timedelta(days=1)
            delta = depart - arrivee
            if delta.seconds > 12 * 3600:
                raise serializers.ValidationError("Les heures travaillées ne peuvent dépasser 12h par jour.")
        return attrs
    
    def create(self, validated_data):
        validated_data['enregistre_par'] = self.context['request'].user
        return super().create(validated_data)


class PointageJourSerializer(serializers.Serializer):
    """Serializer pour le pointage du jour"""
    date = serializers.DateField()
    presences = PresenceSerializer(many=True)


class AffectationSerializer(serializers.ModelSerializer):
    salarie_nom = serializers.SerializerMethodField()
    stock_nom = serializers.SerializerMethodField()
    zone_nom = serializers.SerializerMethodField()
    fonction_nom = serializers.CharField(source='fonction.nom', read_only=True)
    cree_par_nom = serializers.SerializerMethodField()
    
    class Meta:
        model = Affectation
        fields = '__all__'
        read_only_fields = ['cree_par', 'date_creation']
    
    def get_salarie_nom(self, obj):
        return obj.salarie.user.get_full_name()
    
    def get_stock_nom(self, obj):
        return obj.stock.nom if obj.stock else None
    
    def get_zone_nom(self, obj):
        return obj.zone.nom if obj.zone else None
    
    def get_cree_par_nom(self, obj):
        return obj.cree_par.get_full_name() if obj.cree_par else None
    
    def create(self, validated_data):
        validated_data['cree_par'] = self.context['request'].user
        return super().create(validated_data)
    
    def validate(self, attrs):
        # Vérifier qu'au moins stock ou zone est spécifié
        if not attrs.get('stock') and not attrs.get('zone'):
            raise serializers.ValidationError("Veuillez spécifier un stock ou une zone d'affectation.")
        
        # Validation métier: date_fin ne peut pas être avant date_debut
        date_debut = attrs.get('date_debut')
        date_fin = attrs.get('date_fin')
        if date_fin and date_fin < date_debut:
            raise serializers.ValidationError("La date de fin ne peut pas être antérieure à la date de début.")
        return attrs


class CongeSerializer(serializers.ModelSerializer):
    salarie_nom = serializers.SerializerMethodField()
    type_conge_display = serializers.CharField(source='get_type_conge_display', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    approouve_par_nom = serializers.SerializerMethodField()
    cree_par_nom = serializers.SerializerMethodField()
    solde_conge_restant = serializers.SerializerMethodField()
    
    class Meta:
        model = Conge
        fields = '__all__'
        read_only_fields = ['cree_par', 'approouve_par', 'date_creation', 'solde_conge_restant']
    
    def get_solde_conge_restant(self, obj):
        # Exemple simple - TODO: implémenter logique réelle solde congés annuel
        annee = obj.date_debut.year
        conges_pris = Conge.objects.filter(
            salarie=obj.salarie, 
            type_conge='annuel',
            date_debut__year=annee,
            statut='approuve'
        ).aggregate(total_jours=Sum('jours_ouvrables'))['total_jours'] or 0
        solde_max = 30  # 30 jours/an exemple
        return max(0, solde_max - conges_pris)
    
    def get_salarie_nom(self, obj):
        return obj.salarie.user.get_full_name()
    
    def get_approouve_par_nom(self, obj):
        return obj.approouve_par.get_full_name() if obj.approouve_par else None
    
    def get_cree_par_nom(self, obj):
        return obj.cree_par.get_full_name() if obj.cree_par else None
    
    def create(self, validated_data):
        validated_data['cree_par'] = self.context['request'].user
        return super().create(validated_data)


class CongeApprobationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Conge
        fields = ['statut', 'approouve_par']
    
    def update(self, instance, validated_data):
        validated_data['approouve_par'] = self.context['request'].user
        return super().update(instance, validated_data)


class StatisticsSerializer(serializers.Serializer):
    """Serializer pour les statistiques du personnel"""
    total_personnel = serializers.IntegerField()
    presents_aujourdhui = serializers.IntegerField()
    absents_aujourdhui = serializers.IntegerField()
    en_conge = serializers.IntegerField()
    effectif_par_fonction = serializers.ListField()
    effectif_par_zone = serializers.ListField()


# Alias pour compatibilité avec les views
SalarieListSerializer = PersonnelSerializer

