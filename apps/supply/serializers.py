from rest_framework import serializers
from .models import CommandeFournisseur, LigneCommande


class LigneCommandeSerializer(serializers.ModelSerializer):
    produit_nom = serializers.CharField(source='produit.nom', read_only=True)
    montant_total = serializers.ReadOnlyField()
    montant_commande = serializers.ReadOnlyField()
    est_completement_recu = serializers.ReadOnlyField()

    class Meta:
        model = LigneCommande
        fields = ['id', 'produit', 'quantite_commandee', 'quantite_recue', 'prix_unitaire', 
                  'produit_nom', 'montant_total', 'montant_commande', 'est_completement_recu']


class LigneCommandeCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = LigneCommande
        fields = ['produit', 'quantite_commandee', 'quantite_recue', 'prix_unitaire']


class CommandeFournisseurSerializer(serializers.ModelSerializer):
    lignes = LigneCommandeSerializer(many=True, read_only=True)
    fournisseur_nom = serializers.CharField(source='fournisseur.nom', read_only=True)
    stock_nom = serializers.CharField(source='stock_destination.nom', read_only=True)
    montant_total = serializers.ReadOnlyField()
    montant_recu = serializers.ReadOnlyField()
    cree_par_nom = serializers.CharField(source='cree_par.get_full_name', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)

    class Meta:
        model = CommandeFournisseur
        fields = '__all__'
        read_only_fields = ['numero', 'date_creation', 'date_modification', 'cree_par']


class CommandeFournisseurCreateSerializer(serializers.ModelSerializer):
    lignes = LigneCommandeCreateSerializer(many=True)

    class Meta:
        model = CommandeFournisseur
        fields = ['fournisseur', 'stock_destination', 'date_livraison_prevue', 'notes', 'lignes']

    def create(self, validated_data):
        lignes_data = validated_data.pop('lignes')
        commande = CommandeFournisseur.objects.create(
            **validated_data,
            cree_par=self.context['request'].user
        )
        for ligne_data in lignes_data:
            LigneCommande.objects.create(commande=commande, **ligne_data)
        return commande
