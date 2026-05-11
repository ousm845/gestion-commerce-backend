from rest_framework import serializers
from .models import Produit, Categorie, Fournisseur, Client


class CategorieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categorie
        fields = '__all__'


class ProduitSerializer(serializers.ModelSerializer):
    categorie_nom = serializers.CharField(source='categorie.nom', read_only=True)
    marge_beneficiaire = serializers.ReadOnlyField()
    prix_vente_ttc = serializers.ReadOnlyField()

    class Meta:
        model = Produit
        fields = '__all__'
        read_only_fields = ['date_creation', 'date_modification']


class FournisseurSerializer(serializers.ModelSerializer):
    class Meta:
        model = Fournisseur
        fields = '__all__'
        read_only_fields = ['date_creation']


class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = '__all__'
        read_only_fields = ['date_creation', 'solde_credit']
