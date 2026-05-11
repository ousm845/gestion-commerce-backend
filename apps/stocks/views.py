from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Sum, F
from django.db import IntegrityError
from django.db.models.deletion import ProtectedError
from .models import Stock, StockProduit
from .serializers import StockSerializer, StockDetailSerializer, StockProduitSerializer


class StockViewSet(viewsets.ModelViewSet):
    queryset = Stock.objects.all().select_related('zone')
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['zone', 'is_active']
    search_fields = ['nom', 'adresse']
    ordering_fields = ['nom', 'date_creation']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return StockDetailSerializer
        return StockSerializer

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except (IntegrityError, ProtectedError) as e:
            # Catch protected foreign key errors
            return Response(
                {'error': 'Impossible de supprimer ce stock car il est utilisé par d\'autres enregistrements. Veuillez d\'abord supprimer ou modifier les commandes fournisseur associées.'},
                status=status.HTTP_400_BAD_REQUEST
            )

    @action(detail=True, methods=['get'])
    def inventaire(self, request, pk=None):
        stock = self.get_object()
        produits = stock.stock_produits.select_related('produit').all()
        return Response(StockProduitSerializer(produits, many=True).data)

    @action(detail=True, methods=['get'])
    def alertes(self, request, pk=None):
        stock = self.get_object()
        # Utiliser la nouvelle méthode du modèle
        alertes = stock.get_produits_alerte().select_related('produit')
        return Response(StockProduitSerializer(alertes, many=True).data)

    @action(detail=True, methods=['get'])
    def ruptures(self, request, pk=None):
        stock = self.get_object()
        # Produits en rupture (quantité = 0)
        ruptures = stock.get_produits_en_rupture().select_related('produit')
        return Response(StockProduitSerializer(ruptures, many=True).data)

    @action(detail=True, methods=['get'])
    def produits_disponibles(self, request, pk=None):
        """Retourne les produits disponibles dans ce stock"""
        stock = self.get_object()
        produits = stock.get_produits_stock().select_related('produit')
        return Response(StockProduitSerializer(produits, many=True).data)

    @action(detail=True, methods=['get'])
    def produits_rupture(self, request, pk=None):
        """Retourne les produits en rupture de stock"""
        stock = self.get_object()
        produits = stock.get_produits_en_rupture().select_related('produit')
        return Response(StockProduitSerializer(produits, many=True).data)

    @action(detail=True, methods=['get'])
    def verifier_produit(self, request, pk=None):
        """Vérifie la disponibilité d'un produit spécifique"""
        stock = self.get_object()
        produit_id = request.query_params.get('produit_id')
        quantite = request.query_params.get('quantite', 0)
        
        if not produit_id:
            return Response({'error': 'produit_id requis'}, status=400)
        
        try:
            quantite = float(quantite)
        except ValueError:
            return Response({'error': 'quantite invalide'}, status=400)
        
        disponible = stock.is_produit_available(produit_id, quantite)
        quantite_disponible = stock.get_produit_quantite(produit_id)
        
        return Response({
            'produit_id': produit_id,
            'quantite_demandee': quantite,
            'quantite_disponible': float(quantite_disponible),
            'disponible': disponible
        })

    @action(detail=False, methods=['get'])
    def stats(self, request):
        return Response({
            'total': Stock.objects.count(),
            'actifs': Stock.objects.filter(is_active=True).count(),
            'alertes_stock': StockProduit.objects.filter(
                quantite__lte=F('quantite_minimale'), quantite_minimale__gt=0
            ).count(),
            'ruptures_stock': StockProduit.objects.filter(quantite=0).count()
        })


class StockProduitViewSet(viewsets.ModelViewSet):
    queryset = StockProduit.objects.all().select_related('stock', 'produit')
    serializer_class = StockProduitSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['stock', 'produit']
    search_fields = ['produit__nom', 'stock__nom']
