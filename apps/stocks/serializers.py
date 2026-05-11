from rest_framework import serializers
from .models import Stock, StockProduit


class StockProduitSerializer(serializers.ModelSerializer):
    produit_nom = serializers.CharField(source='produit.nom', read_only=True)
    produit_unite = serializers.CharField(source='produit.unite', read_only=True)
    produit_prix_vente = serializers.DecimalField(source='produit.prix_vente', max_digits=12, decimal_places=2, read_only=True)
    alerte_stock_bas = serializers.ReadOnlyField()
    valeur_stock = serializers.ReadOnlyField()
    est_en_rupture = serializers.ReadOnlyField()
    statut_stock = serializers.ReadOnlyField()

    class Meta:
        model = StockProduit
        fields = '__all__'
        read_only_fields = ['date_modification']


class StockSerializer(serializers.ModelSerializer):
    zone_nom = serializers.CharField(source='zone.nom', read_only=True)
    solde_caisse = serializers.ReadOnlyField()
    solde_orange_money = serializers.ReadOnlyField()
    nombre_produits = serializers.SerializerMethodField()

    class Meta:
        model = Stock
        fields = '__all__'
        read_only_fields = ['date_creation', 'date_modification']

    def get_nombre_produits(self, obj):
        return obj.stock_produits.filter(quantite__gt=0).count()


class StockDetailSerializer(StockSerializer):
    stock_produits = StockProduitSerializer(many=True, read_only=True)

    class Meta(StockSerializer.Meta):
        pass
