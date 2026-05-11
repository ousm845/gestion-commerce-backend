from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from .models import Produit, Categorie, Fournisseur, Client
from .serializers import ProduitSerializer, CategorieSerializer, FournisseurSerializer, ClientSerializer


class CategorieViewSet(viewsets.ModelViewSet):
    queryset = Categorie.objects.all()
    serializer_class = CategorieSerializer
    search_fields = ['nom']


class ProduitViewSet(viewsets.ModelViewSet):
    queryset = Produit.objects.all().select_related('categorie')
    serializer_class = ProduitSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['categorie', 'is_active', 'unite']
    search_fields = ['reference', 'nom', 'description']
    ordering_fields = ['nom', 'prix_vente', 'prix_achat', 'date_creation']

    @action(detail=False, methods=['get'])
    def stats(self, request):
        from django.db.models import Avg
        return Response({
            'total': Produit.objects.count(),
            'actifs': Produit.objects.filter(is_active=True).count(),
            'marge_moyenne': Produit.objects.filter(prix_achat__gt=0).extra(
                select={'marge': '(prix_vente - prix_achat) / prix_achat * 100'}
            ).values('marge')
        })


class FournisseurViewSet(viewsets.ModelViewSet):
    queryset = Fournisseur.objects.all()
    serializer_class = FournisseurSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ['nom', 'contact', 'telephone', 'email']
    ordering_fields = ['nom', 'date_creation']


class ClientViewSet(viewsets.ModelViewSet):
    queryset = Client.objects.all()
    serializer_class = ClientSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['is_active']
    search_fields = ['nom', 'contact', 'telephone', 'email']
    ordering_fields = ['nom', 'solde_credit', 'date_creation']

    @action(detail=False, methods=['get'])
    def debiteurs(self, request):
        """Clients avec solde crédit > 0"""
        clients = Client.objects.filter(solde_credit__gt=0).order_by('-solde_credit')
        return Response(ClientSerializer(clients, many=True).data)
