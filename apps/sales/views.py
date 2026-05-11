from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.db.models import Sum, Count, F, ExpressionWrapper, DecimalField
from django.utils import timezone
from decimal import Decimal
import datetime
from .models import Vente, LigneVente, Facture, LigneFacture
from .serializers import (
    VenteSerializer, VenteCreateSerializer,
    FactureSerializer, FactureCreateSerializer
)


class VenteViewSet(viewsets.ModelViewSet):
    queryset = Vente.objects.all().select_related(
        'client', 'stock', 'cree_par'
    ).prefetch_related('lignes__produit')
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['statut', 'client', 'stock', 'mode_paiement']
    search_fields = ['numero', 'client__nom']
    ordering = ['-date_vente']

    def get_serializer_class(self):
        if self.action == 'create':
            return VenteCreateSerializer
        return VenteSerializer

    @action(detail=True, methods=['post'])
    def payer(self, request, pk=None):
        """Enregistrer un paiement supplémentaire et mettre à jour la caisse"""
        from apps.finance.models import Caisse, MouvementFinancier
        
        vente = self.get_object()
        montant = request.data.get('montant', 0)
        mode = request.data.get('mode_paiement', 'espece')

        if float(montant) <= 0:
            return Response({'error': 'Montant invalide.'}, status=400)

        montant_decimal = Decimal(str(montant))
        vente.montant_paye += montant_decimal
        vente.mode_paiement = mode
        
        # Mettre à jour le solde client
        if vente.client:
            vente.client.solde_credit -= montant_decimal
            vente.client.save()
        
        # Mettre à jour la caisse automatiquement
        # Obtenir la caisse associée au stock
        caisse = vente.stock.caisses.filter(is_active=True).first()
        
        # Si pas de caisse active, en créer une automatiquement
        if not caisse:
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"Pas de caisse active pour le stock {vente.stock.nom} - création automatique dans payer")
            caisse = Caisse.objects.create(
                stock=vente.stock,
                nom='Caisse Principale',
                is_active=True,
                solde_especes=0,
                solde_orange_money=0,
                solde_wave=0,
                solde_carte=0
            )
            logger.warning(f"Caisse créée: {caisse.nom} pour stock {vente.stock.nom}")
        
        # Mapper le mode de paiement au champ de caisse
        mode_to_field = {
            'espece': 'solde_especes',
            'orange_money': 'solde_orange_money',
            'wave': 'solde_wave',
            'carte': 'solde_carte'
        }
        
        field_name = mode_to_field.get(mode, 'solde_especes')
        setattr(caisse, field_name, getattr(caisse, field_name) + montant_decimal)
        caisse.save()
        
        # Enregistrer le mouvement financier
        MouvementFinancier.objects.create(
            type='entree',
            source='vente',
            montant=montant_decimal,
            description=f"Vente {vente.numero} - {mode}",
            caisse=caisse
        )

        vente.save()

        return Response(VenteSerializer(vente).data)

    @action(detail=True, methods=['post'])
    def generer_facture(self, request, pk=None):
        """Générer une facture pour cette vente"""
        vente = self.get_object()
        
        # Vérifier si une facture existe déjà
        if hasattr(vente, 'facture'):
            return Response({'error': 'Une facture existe déjà pour cette vente.'}, status=400)
        
        # Créer la facture
        facture = Facture.objects.create(vente=vente)
        
        # Créer les lignes de facture
        for ligne_vente in vente.lignes.all():
            LigneFacture.objects.create(
                facture=facture,
                produit_nom=ligne_vente.produit.nom,
                produit_reference=ligne_vente.produit.reference or '',
                quantite=ligne_vente.quantite,
                unite=ligne_vente.produit.unite or '',
                prix_unitaire=ligne_vente.prix_unitaire,
                remise=ligne_vente.remise,
                montant_brut=ligne_vente.montant_brut,
                montant_net=ligne_vente.montant_net
            )
        
        # Sauvegarder pour calculer les totaux
        facture.save()
        
        return Response(FactureSerializer(facture).data)

    @action(detail=True, methods=['get'])
    def TELECHARGER_FACTURE(self, request, pk=None):
        """Télécharger la facture PDF"""
        vente = self.get_object()
        try:
            facture = vente.facture
            return Response({'message': 'PDF à générer', 'facture_id': facture.id})
        except Facture.DoesNotExist:
            return Response({'error': 'Aucune facture pour cette vente.'}, status=404)

    @action(detail=False, methods=['get'])
    def stats(self, request):
        today = timezone.now().date()
        month_start = today.replace(day=1)
        ventes_today = Vente.objects.filter(date_vente__date=today)
        
        produits_plus_vendus = list(LigneVente.objects.filter(
            vente__date_vente__date__gte=month_start
        ).values(
            'produit__id', 'produit__nom'
        ).annotate(
            quantite_vendue=Sum('quantite'),
            chiffre_affaires=Sum(ExpressionWrapper(
                F('quantite') * F('prix_unitaire') * (1 - F('remise') / 100),
                output_field=DecimalField(max_digits=14, decimal_places=2)
            ))
        ).order_by('-quantite_vendue')[:10])

        last_7_days = []
        for i in range(6, -1, -1):
            day = today - datetime.timedelta(days=i)
            day_ventes = Vente.objects.filter(date_vente__date=day)
            last_7_days.append({
                'date': day.strftime('%Y-%m-%d'),
                'jour': day.strftime('%a'),
                'nombre': day_ventes.count(),
                'chiffre_affaires': day_ventes.aggregate(ca=Sum('montant_total'))['ca'] or 0
            })

        return Response({
            'total_ventes': Vente.objects.count(),
            'chiffre_affaires_total': Vente.objects.aggregate(ca=Sum('montant_total'))['ca'] or 0,
            'chiffre_affaires_mois': Vente.objects.filter(
                date_vente__date__gte=month_start
            ).aggregate(ca=Sum('montant_total'))['ca'] or 0,
            'ventes_aujourdhui': {
                'nombre': ventes_today.count(),
                'chiffre_affaires': ventes_today.aggregate(ca=Sum('montant_total'))['ca'] or 0,
                'clients_servis': ventes_today.values('client').distinct().count()
            },
            'produits_plus_vendus': produits_plus_vendus,
            'ventes_7_derniers_jours': last_7_days,
            'en_credit': Vente.objects.filter(statut__in=['credit', 'partiel']).count(),
            'montant_credit_total': Vente.objects.filter(statut__in=['credit', 'partiel']).aggregate(
                m=Sum('montant_total')
            )['m'] or 0,
        })


class FactureViewSet(viewsets.ModelViewSet):
    # Ajouter prefetch_related pour charger les lignes
    queryset = Facture.objects.all().select_related(
        'vente__client', 'vente__stock'
    ).prefetch_related('lignes')
    serializer_class = FactureSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['statut']
    search_fields = ['numero_facture', 'client_nom']
    ordering = ['-date_facture']

    def get_serializer_class(self):
        if self.action == 'create':
            return FactureCreateSerializer
        return FactureSerializer

    @action(detail=True, methods=['get'])
    def TELECHARGER(self, request, pk=None):
        """Télécharger la facture PDF"""
        facture = self.get_object()
        return Response({
            'numero_facture': facture.numero_facture,
            'client': facture.client_nom,
            'montant_total': float(facture.montant_total),
            'lignes': FactureSerializer(facture).data.get('lignes', [])
        })

    @action(detail=False, methods=['get'])
    def non_reglees(self, request):
        """Liste des factures non réglées"""
        factures = Facture.objects.exclude(statut=Facture.StatutFacture.REGLEE)
        return Response(FactureSerializer(factures, many=True).data)
