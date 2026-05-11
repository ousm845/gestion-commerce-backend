from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.db.models import Sum
from django.db import transaction
from django.utils import timezone
from decimal import Decimal
import datetime

from .models import (
    Caisse, CompteOrangeMoney, Depense, MouvementFinancier,
    TypeContrat, Salarie, BulletinPaie,
    CompteComptable, Journal, EcritureComptable, LigneEcriture
)
from .serializers import (
    CaisseSerializer, CompteOrangeMoneySerializer, DepenseSerializer, MouvementFinancierSerializer,
    TypeContratSerializer, SalarieSerializer, SalarieCreateSerializer, BulletinPaieSerializer, BulletinPaieCreateSerializer,
    CompteComptableSerializer, JournalSerializer, EcritureComptableSerializer, LigneEcritureSerializer
)


class CaisseViewSet(viewsets.ModelViewSet):
    queryset = Caisse.objects.all().select_related('stock')
    serializer_class = CaisseSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['stock', 'is_active']
    search_fields = ['nom']

    @action(detail=True, methods=['get'], url_path='historique')
    def historique(self, request, pk=None):
        """Récupérer l'historique des mouvements de la caisse"""
        caisse = self.get_object()
        mouvements = MouvementFinancier.objects.filter(caisse=caisse).order_by('-date_mouvement')[:50]
        return Response(MouvementFinancierSerializer(mouvements, many=True).data)

    @action(detail=True, methods=['post'])
    def ajuster(self, request, pk=None):
        """Ajuster le solde de la caisse par moyen de paiement"""
        caisse = self.get_object()
        montant = Decimal(str(request.data.get('montant', 0)))
        type_op = request.data.get('type', 'entree')
        mode_paiement = request.data.get('mode_paiement', 'espece')
        description = request.data.get('description', '')

        mode_to_field = {
            'espece': 'solde_especes',
            'orange_money': 'solde_orange_money',
            'wave': 'solde_wave',
            'carte': 'solde_carte'
        }

        field_name = mode_to_field.get(mode_paiement, 'solde_especes')
        
        if type_op == 'entree':
            setattr(caisse, field_name, getattr(caisse, field_name) + montant)
        else:
            if getattr(caisse, field_name) < montant:
                return Response({'error': f'Solde insuffisant en {mode_paiement}.'}, status=400)
            setattr(caisse, field_name, getattr(caisse, field_name) - montant)

        caisse.save()
        
        # Créer l'historique du mouvement
        MouvementFinancier.objects.create(
            type=type_op,
            source='ajustement',
            montant=montant,
            description=description or f'Ajustement {mode_paiement}',
            caisse=caisse
        )
        return Response(CaisseSerializer(caisse).data)

    @action(detail=True, methods=['post'])
    def ouvrir_journee(self, request, pk=None):
        caisse = self.get_object()
        caisse.solde_ouverture = Decimal(str(request.data.get('solde_ouverture', 0)))
        caisse.save()
        return Response(CaisseSerializer(caisse).data)

    @action(detail=True, methods=['post'])
    def fermer_journee(self, request, pk=None):
        caisse = self.get_object()
        caisse.solde_fermeture = Decimal(str(request.data.get('solde_fermeture', 0)))
        caisse.save()
        return Response(CaisseSerializer(caisse).data)


class CompteOrangeMoneyViewSet(viewsets.ModelViewSet):
    queryset = CompteOrangeMoney.objects.all().select_related('stock')
    serializer_class = CompteOrangeMoneySerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['stock', 'is_active']


class DepenseViewSet(viewsets.ModelViewSet):
    queryset = Depense.objects.all().select_related('cree_par', 'caisse', 'compte_om')
    serializer_class = DepenseSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['categorie', 'source']
    search_fields = ['libelle', 'description']
    ordering = ['-date_depense']

    def create(self, request, *args, **kwargs):
        # Get raw data from request
        libelle = request.data.get('libelle')
        categorie = request.data.get('categorie', 'autre')
        montant = request.data.get('montant')
        source = request.data.get('source', 'caisse')
        caisse_id = request.data.get('caisse')
        compte_om_id = request.data.get('compte_om')
        date_depense = request.data.get('date_depense')
        
        # Convert IDs to objects
        caisse = None
        compte_om = None
        
        if source == 'caisse' and caisse_id:
            try:
                caisse = Caisse.objects.get(id=int(caisse_id))
            except (ValueError, Caisse.DoesNotExist):
                pass
        elif source == 'orange_money' and compte_om_id:
            try:
                compte_om = CompteOrangeMoney.objects.get(id=int(compte_om_id))
            except (ValueError, CompteOrangeMoney.DoesNotExist):
                pass
        
        # Create the depense directly
        depense = Depense.objects.create(
            libelle=libelle,
            categorie=categorie,
            montant=montant,
            source=source,
            caisse=caisse,
            compte_om=compte_om,
            date_depense=date_depense,
            cree_par=request.user
        )
        
        # Update the cash register balance and create history
        if source == 'caisse' and caisse:
            caisse.solde_especes -= Decimal(str(montant))
            caisse.save()
            
            MouvementFinancier.objects.create(
                type='sortie',
                source='depense',
                montant=Decimal(str(montant)),
                description=f"{libelle} - {categorie}",
                caisse=caisse
            )
            
        elif source == 'orange_money' and compte_om:
            compte_om.solde -= Decimal(str(montant))
            compte_om.save()
            
            MouvementFinancier.objects.create(
                type='sortie',
                source='depense',
                montant=Decimal(str(montant)),
                description=f"{libelle} - {categorie}",
                compte_om=compte_om
            )
        
        serializer = self.get_serializer(depense)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'])
    def stats(self, request):
        today = timezone.now().date()
        month_start = today.replace(day=1)
        return Response({
            'total_mois': Depense.objects.filter(date_depense__gte=month_start).aggregate(t=Sum('montant'))['t'] or 0,
            'par_categorie': list(Depense.objects.values('categorie').annotate(total=Sum('montant'))),
        })


class MouvementFinancierViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MouvementFinancier.objects.all()
    serializer_class = MouvementFinancierSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['type', 'source', 'caisse', 'compte_om']
    ordering = ['-date_mouvement']


class TableauBordComptableViewSet(viewsets.ViewSet):
    """Tableau de bord comptable: Revenus, Dépenses, Bénéfices"""

    def list(self, request):
        from apps.sales.models import Vente
        
        today = timezone.now().date()
        month_start = today.replace(day=1)
        year_start = today.replace(month=1, day=1)
        
        revenus_mois = Vente.objects.filter(
            date_vente__date__gte=month_start,
            statut__in=['paye', 'partiel']
        ).aggregate(total=Sum('montant_total'))['total'] or 0
        
        revenus_annee = Vente.objects.filter(
            date_vente__date__gte=year_start,
            statut__in=['paye', 'partiel']
        ).aggregate(total=Sum('montant_total'))['total'] or 0
        
        depenses_mois = Depense.objects.filter(date_depense__gte=month_start)
        depenses_par_categorie = list(
            depenses_mois.values('categorie').annotate(total=Sum('montant'))
        )
        
        total_depenses_mois = depenses_mois.aggregate(t=Sum('montant'))['t'] or 0
        
        salaries_mois = BulletinPaie.objects.filter(
            periode_fin__gte=month_start,
            statut=BulletinPaie.StatutPaie.PAYE
        ).aggregate(total=Sum('net_a_payer'))['total'] or 0
        
        charges = {
            'loyer': 0,
            'electricite': 0,
            'eau': 0,
            'internet': 0,
            'autres': 0
        }
        
        for cat in depenses_par_categorie:
            cat_name = cat.get('categorie', '')
            if cat_name == 'loyer':
                charges['loyer'] = cat['total']
            elif cat_name == 'autres':
                charges['autres'] = cat['total']
        
        charges['autres'] = total_depenses_mois - salaries_mois - charges['loyer']
        
        beneficiaire_mois = revenus_mois - total_depenses_mois - salaries_mois
        beneficiaire_annee = revenus_annee - (Depense.objects.filter(date_depense__gte=year_start).aggregate(t=Sum('montant'))['t'] or 0)
        
        graphique_mensuel = []
        for i in range(5, -1, -1):
            current_month = today.replace(day=1) - datetime.timedelta(days=i*30)
            next_month = (current_month + datetime.timedelta(days=32)).replace(day=1)
            
            mois_ventes = Vente.objects.filter(
                date_vente__date__gte=current_month,
                date_vente__date__lt=next_month,
                statut__in=['paye', 'partiel']
            ).aggregate(t=Sum('montant_total'))['t'] or 0
            
            mois_depenses = Depense.objects.filter(
                date_depense__gte=current_month,
                date_depense__lt=next_month
            ).aggregate(t=Sum('montant'))['t'] or 0
            
            graphique_mensuel.append({
                'mois': current_month.strftime('%b'),
                'mois_complet': current_month.strftime('%Y-%m'),
                'revenus': float(mois_ventes),
                'depenses': float(mois_depenses),
                'beneficiaire': float(mois_ventes) - float(mois_depenses)
            })
        
        # Use model's property to calculate total
        total_caisse = sum(c.solde for c in Caisse.objects.all())
        
        return Response({
            'periode': {
                'mois': today.strftime('%B %Y'),
                'annee': today.year
            },
            'revenus': {
                'mois': float(revenus_mois),
                'annee': float(revenus_annee)
            },
            'depenses': {
                'mois': float(total_depenses_mois),
                'annee': float(Depense.objects.filter(date_depense__gte=year_start).aggregate(t=Sum('montant'))['t'] or 0),
                'par_categorie': depenses_par_categorie
            },
            'salaires': {
                'mois': float(salaries_mois),
                'annee': float(BulletinPaie.objects.filter(
                    periode_fin__gte=year_start,
                    statut=BulletinPaie.StatutPaie.PAYE
                ).aggregate(t=Sum('net_a_payer'))['t'] or 0)
            },
            'charges': charges,
            'beneficiaire': {
                'mois': float(beneficiaire_mois),
                'annee': float(beneficiaire_annee),
                'marge_mois': round((beneficiaire_mois / revenus_mois * 100), 1) if revenus_mois > 0 else 0
            },
            'graphique_mensuel': graphique_mensuel,
            'solde_caisse': float(total_caisse)
        })


class TypeContratViewSet(viewsets.ModelViewSet):
    queryset = TypeContrat.objects.all()
    serializer_class = TypeContratSerializer
    filter_backends = [SearchFilter]
    search_fields = ['nom', 'description']


class SalarieViewSet(viewsets.ModelViewSet):
    queryset = Salarie.objects.all().select_related('user', 'type_contrat')
    serializer_class = SalarieSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['statut', 'type_contrat']
    search_fields = ['user__first_name', 'user__last_name', 'numero_cnps', 'numero_carte_identite']
    ordering = ['-date_creation']

    def get_serializer_class(self):
        if self.action == 'create':
            return SalarieCreateSerializer
        return SalarieSerializer

    @action(detail=False, methods=['get'])
    def actifs(self, request):
        salaries = Salarie.objects.filter(statut=Salarie.Statut.ACTIF).select_related('user', 'type_contrat')
        return Response(SalarieSerializer(salaries, many=True).data)

    @action(detail=True, methods=['post'])
    def resilier(self, request, pk=None):
        salarie = self.get_object()
        nouveau_statut = request.data.get('statut', Salarie.Statut.LICENCIEMENT)
        salarie.statut = nouveau_statut
        salarie.save()
        return Response(SalarieSerializer(salarie).data)


class BulletinPaieViewSet(viewsets.ModelViewSet):
    queryset = BulletinPaie.objects.all().select_related(
        'salarie__user', 'salarie__type_contrat', 'source_paiement', 'compte_om', 'cree_par'
    )
    serializer_class = BulletinPaieSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['statut', 'salarie']
    ordering = ['-periode_fin']

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return BulletinPaieCreateSerializer
        return BulletinPaieSerializer

    def perform_create(self, serializer):
        serializer.save(cree_par=self.request.user)

    @action(detail=True, methods=['get'])
    def telecharger(self, request, pk=None):
        """Génère et télécharge le PDF du bulletin de paie"""
        from django.http import HttpResponse
        from .bulletin_pdf import generate_bulletin_pdf
        
        bulletin = self.get_object()
        pdf_content = generate_bulletin_pdf(bulletin)
        
        filename = f"bulletin_paie_{bulletin.salarie.user.get_full_name().replace(' ', '_')}_{bulletin.periode_fin.strftime('%Y%m')}.pdf"
        
        response = HttpResponse(pdf_content, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response

    @action(detail=True, methods=['post'])
    def envoyer_email(self, request, pk=None):
        """Envoie le bulletin de paie par email"""
        from .bulletin_pdf import send_bulletin_email
        from django.core.mail import send_mail
        from django.conf import settings
        
        bulletin = self.get_object()
        salarie = bulletin.salarie
        user = salarie.user
        
        # Obtenir l'email du destinataire
        email_to = request.data.get('email')
        if not email_to:
            # Utiliser l'email de l'utilisateur
            email_to = user.email
            
        if not email_to:
            return Response({'error': 'Aucune adresse email trouvée.'}, status=400)
        
        # Générer le PDF
        from .bulletin_pdf import generate_bulletin_pdf
        pdf_content = generate_bulletin_pdf(bulletin)
        
        # Préparer l'email
        subject = f"Bulletin de paie - {bulletin.periode_fin.strftime('%B %Y').capitalize()}"
        
        message = f"""Bonjour {user.get_full_name() or user.first_name},

Veuillez trouver ci-joint votre bulletin de paie pour la période du {bulletin.periode_debut.strftime('%d/%m/%Y')} au {bulletin.periode_fin.strftime('%d/%m/%Y')}.

Montant net à payer: {float(bulletin.net_a_payer):,.0f} FCA

Ce bulletin est également disponible sur votre espace personnel.

Cordialement,
La Direction
"""
        
        # Envoyer l'email
        try:
            send_mail(
                subject=subject,
                message=message,
                from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@sylidigit.com'),
                recipient_list=[email_to],
                fail_silently=False,
            )
            return Response({'message': f'Bulletin envoyé à {email_to}'})
        except Exception as e:
            return Response({'error': str(e)}, status=500)

    @action(detail=True, methods=['post'])
    def valider(self, request, pk=None):
        bulletin = self.get_object()
        if bulletin.statut != BulletinPaie.StatutPaie.BROUILLON:
            return Response({'error': 'Seuls les bulletins en brouillon peuvent être validés.'}, status=400)
        bulletin.statut = BulletinPaie.StatutPaie.VALIDE
        bulletin.save()
        return Response(BulletinPaieSerializer(bulletin).data)

    @action(detail=True, methods=['post'])
    def payer(self, request, pk=None):
        from decimal import Decimal
        bulletin = self.get_object()
        
        if bulletin.statut != BulletinPaie.StatutPaie.VALIDE:
            return Response({'error': 'Le bulletin doit être validé avant le paiement.'}, status=400)
        
        source = request.data.get('source', 'caisse')
        
        if source == 'caisse':
            if not bulletin.source_paiement:
                return Response({'error': 'Aucune caisse sélectionnée.'}, status=400)
            if bulletin.source_paiement.solde < bulletin.net_a_payer:
                return Response({'error': 'Solde insuffisant dans la caisse.'}, status=400)
            bulletin.source_paiement.solde_especes -= bulletin.net_a_payer
            bulletin.source_paiement.save()
            
            # Créer l'historique du mouvement
            MouvementFinancier.objects.create(
                type='sortie',
                source='paie',
                montant=bulletin.net_a_payer,
                description=f"Paie {bulletin.salarie.user.get_full_name()} - {bulletin.periode_fin}",
                caisse=bulletin.source_paiement
            )
            
        elif source == 'orange_money':
            if not bulletin.compte_om:
                return Response({'error': 'Aucun compte Orange Money sélectionné.'}, status=400)
            if bulletin.compte_om.solde < bulletin.net_a_payer:
                return Response({'error': 'Solde insuffisant sur le compte Orange Money.'}, status=400)
            bulletin.compte_om.solde -= bulletin.net_a_payer
            bulletin.compte_om.save()
            
            # Créer l'historique du mouvement
            MouvementFinancier.objects.create(
                type='sortie',
                source='paie',
                montant=bulletin.net_a_payer,
                description=f"Paie {bulletin.salarie.user.get_full_name()} - {bulletin.periode_fin}",
                compte_om=bulletin.compte_om
            )
        
        bulletin.statut = BulletinPaie.StatutPaie.PAYE
        bulletin.save()
        
        return Response(BulletinPaieSerializer(bulletin).data)

    @action(detail=False, methods=['get'])
    def stats(self, request):
        today = timezone.now().date()
        month_start = today.replace(day=1)
        
        bulletins_mois = BulletinPaie.objects.filter(periode_fin__gte=month_start)
        
        return Response({
            'total_payes': bulletins_mois.filter(statut=BulletinPaie.StatutPaie.PAYE).aggregate(t=Sum('net_a_payer'))['t'] or 0,
            'total_a_payer': bulletins_mois.filter(statut=BulletinPaie.StatutPaie.VALIDE).aggregate(t=Sum('net_a_payer'))['t'] or 0,
            'nombre_bulletins': bulletins_mois.count(),
        })


class CompteComptableViewSet(viewsets.ModelViewSet):
    queryset = CompteComptable.objects.all().select_related('compte_parent')
    serializer_class = CompteComptableSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['nature', 'is_active']
    search_fields = ['numero', 'nom']
    ordering = ['numero']

    @action(detail=False, methods=['get'])
    def plan_comptable(self, request):
        comptes = CompteComptable.objects.filter(is_active=True).select_related('compte_parent')
        return Response(CompteComptableSerializer(comptes, many=True).data)


class JournalViewSet(viewsets.ModelViewSet):
    queryset = Journal.objects.all()
    serializer_class = JournalSerializer
    filter_backends = [SearchFilter]
    search_fields = ['code', 'nom']


class EcritureComptableViewSet(viewsets.ModelViewSet):
    queryset = EcritureComptable.objects.all().select_related('journal', 'cree_par', 'valide_par')
    serializer_class = EcritureComptableSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['journal', 'is_active']
    search_fields = ['numero_piece', 'libelle']
    ordering = ['-date_ecriture', '-id']

    def perform_create(self, serializer):
        ecriture = serializer.save(cree_par=self.request.user)
        self._validate_balance(ecriture)

    def perform_update(self, serializer):
        ecriture = serializer.save()
        self._validate_balance(ecriture)

    def _validate_balance(self, ecriture):
        total_debit = sum(l.montant for l in ecriture.lignes.filter(type_ligne='debit'))
        total_credit = sum(l.montant for l in ecriture.lignes.filter(type_ligne='credit'))
        
        if total_debit != total_credit:
            ecriture.delete()
            raise Exception(f"L'écriture n'est pas équilibrée: Débit={total_debit}, Crédit={total_credit}")

    @action(detail=True, methods=['post'])
    def valider(self, request, pk=None):
        ecriture = self.get_object()
        if ecriture.valide_par:
            return Response({'error': 'Cette écriture est déjà validée.'}, status=400)
        
        ecriture.valide_par = request.user
        ecriture.save()
        return Response(EcritureComptableSerializer(ecriture).data)

    @action(detail=True, methods=['post'])
    def invalidate(self, request, pk=None):
        ecriture = self.get_object()
        ecriture.valide_par = None
        ecriture.save()
        return Response(EcritureComptableSerializer(ecriture).data)

    @action(detail=False, methods=['get'])
    def grand_livre(self, request):
        compte_id = request.query_params.get('compte')
        date_debut = request.query_params.get('date_debut')
        date_fin = request.query_params.get('date_fin')
        
        lignes = LigneEcriture.objects.filter(
            compte_id=compte_id,
            ecriture__is_active=True,
            ecriture__valide_par__isnull=False
        ).select_related('ecriture')
        
        if date_debut:
            lignes = lignes.filter(ecriture__date_ecriture__gte=date_debut)
        if date_fin:
            lignes = lignes.filter(ecriture__date_ecriture__lte=date_fin)
        
        return Response(LigneEcritureSerializer(lignes, many=True).data)

    @action(detail=False, methods=['get'])
    def balance(self, request):
        comptes = CompteComptable.objects.filter(is_active=True)
        balance_data = []
        
        for compte in comptes:
            soldes = compte.solde
            balance_data.append({
                'numero': compte.numero,
                'nom': compte.nom,
                'nature': compte.nature,
                'solde': soldes
            })
        
        return Response(balance_data)


class LigneEcritureViewSet(viewsets.ModelViewSet):
    queryset = LigneEcriture.objects.all().select_related('compte', 'ecriture__journal')
    serializer_class = LigneEcritureSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['ecriture', 'compte', 'type_ligne']
