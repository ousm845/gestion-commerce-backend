from rest_framework import serializers
from .models import Transfert, LigneTransfert


class LigneTransfertSerializer(serializers.ModelSerializer):
    produit_nom = serializers.CharField(source='produit.nom', read_only=True)
    produit_unite = serializers.CharField(source='produit.unite', read_only=True)

    class Meta:
        model = LigneTransfert
        fields = ['id', 'produit', 'quantite', 'produit_nom', 'produit_unite']


class LigneTransfertCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = LigneTransfert
        fields = ['produit', 'quantite']


class TransfertSerializer(serializers.ModelSerializer):
    lignes = LigneTransfertSerializer(many=True, read_only=True)
    source_nom = serializers.CharField(source='stock_source.nom', read_only=True)
    destination_nom = serializers.CharField(source='stock_destination.nom', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    cree_par_nom = serializers.CharField(source='cree_par.get_full_name', read_only=True)

    class Meta:
        model = Transfert
        fields = '__all__'
        read_only_fields = ['numero', 'date_creation', 'cree_par']


class TransfertCreateSerializer(serializers.ModelSerializer):
    lignes = LigneTransfertCreateSerializer(many=True)

    class Meta:
        model = Transfert
        fields = ['stock_source', 'stock_destination', 'notes', 'lignes']

    def validate(self, attrs):
        if attrs['stock_source'] == attrs['stock_destination']:
            raise serializers.ValidationError('Le stock source et destination ne peuvent pas être identiques.')
        return attrs

    def create(self, validated_data):
        lignes_data = validated_data.pop('lignes')
        transfert = Transfert.objects.create(**validated_data, cree_par=self.context['request'].user)
        for ligne in lignes_data:
            LigneTransfert.objects.create(transfert=transfert, **ligne)
        return transfert
