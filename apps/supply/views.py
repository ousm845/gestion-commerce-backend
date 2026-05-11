from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.db import transaction
from decimal import Decimal
from .models import CommandeFournisseur, LigneCommande
from .serializers import CommandeFournisseurSerializer, CommandeFournisseurCreateSerializer


class CommandeFournisseurViewSet(viewsets.ModelViewSet):
    queryset = CommandeFournisseur.objects.all().select_related(
        'fournisseur', 'stock_destination', 'cree_par'
    ).prefetch_related('lignes__produit')
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['statut', 'fournisseur', 'stock_destination']
    search_fields = ['numero', 'fournisseur__nom']
    ordering_fields = ['date_commande', 'date_creation']
    ordering = ['-date_creation']

    def get_serializer_class(self):
        if self.action == 'create':
            return CommandeFournisseurCreateSerializer
        return CommandeFournisseurSerializer

    @action(detail=True, methods=['post'])
    def valider(self, request, pk=None):
        commande = self.get_object()
        if commande.statut != CommandeFournisseur.Statut.BROUILLON:
            return Response({'error': 'Seules les commandes en brouillon peuvent être validées.'}, status=400)
        commande.statut = CommandeFournisseur.Statut.VALIDEE
        commande.valide_par = request.user
        commande.save()
        return Response(CommandeFournisseurSerializer(commande).data)

    @action(detail=True, methods=['post'])
    def receptionner(self, request, pk=None):
        """Réceptionner les produits et mettre à jour le stock"""
        commande = self.get_object()
        if commande.statut not in [CommandeFournisseur.Statut.VALIDEE, CommandeFournisseur.Statut.EN_COURS]:
            return Response({'error': 'Commande non validée.'}, status=400)

        quantites = request.data.get('quantites', {})  # {ligne_id: quantite_recue}

        with transaction.atomic():
            from apps.stocks.models import StockProduit
            for ligne_id, qte_recue in quantites.items():
                try:
                    ligne = commande.lignes.get(id=ligne_id)
                    ligne.quantite_recue = qte_recue
                    ligne.save()
                    # Mise à jour stock
                    sp, created = StockProduit.objects.get_or_create(
                        stock=commande.stock_destination,
                        produit=ligne.produit,
                        defaults={'quantite': 0}
                    )
                    # Fix: Convertir en Decimal pour éviter l'erreur TypeError
                    sp.quantite += Decimal(str(qte_recue))
                    sp.save()
                except LigneCommande.DoesNotExist:
                    pass

            commande.statut = CommandeFournisseur.Statut.RECUE
            commande.date_reception = timezone.now()
            commande.save()

        return Response(CommandeFournisseurSerializer(commande).data)

    @action(detail=True, methods=['post'])
    def annuler(self, request, pk=None):
        commande = self.get_object()
        if commande.statut == CommandeFournisseur.Statut.RECUE:
            return Response({'error': 'Impossible d\'annuler une commande déjà reçue.'}, status=400)
        commande.statut = CommandeFournisseur.Statut.ANNULEE
        commande.save()
        return Response(CommandeFournisseurSerializer(commande).data)
