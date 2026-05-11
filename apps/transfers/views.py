from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.db import transaction
from django.utils import timezone
from .models import Transfert, LigneTransfert
from .serializers import TransfertSerializer, TransfertCreateSerializer


class TransfertViewSet(viewsets.ModelViewSet):
    queryset = Transfert.objects.all().select_related(
        'stock_source', 'stock_destination', 'cree_par'
    ).prefetch_related('lignes__produit')
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['statut', 'stock_source', 'stock_destination']
    search_fields = ['numero', 'notes']
    ordering = ['-date_creation']

    def get_serializer_class(self):
        if self.action == 'create':
            return TransfertCreateSerializer
        return TransfertSerializer

    @action(detail=True, methods=['post'])
    def confirmer(self, request, pk=None):
        try:
            transfert = self.get_object()
        except Exception as e:
            return Response({'error': f'Transfert non trouvé: {str(e)}'}, status=404)
        
        # Debug: log the current status
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Confirmer called for transfer {pk}, current status: {transfert.statut}")
        
        if transfert.statut != Transfert.Statut.EN_ATTENTE:
            return Response({
                'error': f'Seuls les transferts en attente peuvent être confirmés. Statut actuel: {transfert.statut}',
                'current_status': transfert.statut,
                'expected_status': Transfert.Statut.EN_ATTENTE
            }, status=400)

        with transaction.atomic():
            from apps.stocks.models import StockProduit
            for ligne in transfert.lignes.all():
                # Déduire du stock source
                try:
                    sp_source = StockProduit.objects.get(stock=transfert.stock_source, produit=ligne.produit)
                    if sp_source.quantite < ligne.quantite:
                        return Response({'error': f'Stock insuffisant pour {ligne.produit.nom}'}, status=400)
                    sp_source.quantite -= ligne.quantite
                    sp_source.save()
                except StockProduit.DoesNotExist:
                    return Response({'error': f'Produit {ligne.produit.nom} non disponible dans le stock source.'}, status=400)

                # Ajouter au stock destination
                sp_dest, _ = StockProduit.objects.get_or_create(
                    stock=transfert.stock_destination, produit=ligne.produit, defaults={'quantite': 0}
                )
                sp_dest.quantite += ligne.quantite
                sp_dest.save()

            transfert.statut = Transfert.Statut.RECU
            transfert.confirme_par = request.user
            transfert.date_reception = timezone.now()
            transfert.save()

        return Response(TransfertSerializer(transfert).data)

    @action(detail=True, methods=['post'])
    def annuler(self, request, pk=None):
        transfert = self.get_object()
        if transfert.statut in [Transfert.Statut.RECU, Transfert.Statut.ANNULE]:
            return Response({'error': 'Ce transfert ne peut plus être annulé.'}, status=400)
        transfert.statut = Transfert.Statut.ANNULE
        transfert.save()
        return Response(TransfertSerializer(transfert).data)
