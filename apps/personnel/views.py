from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .permissions import IsHRPermission, IsSelfPointer
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.db.models import Count, Q, Sum
from django.utils import timezone
from django.conf import settings
from datetime import date, timedelta
from .models import Fonction, Presence, Affectation, Conge
from .serializers import (
    FonctionSerializer, PresenceSerializer, PresenceCreateSerializer,
    AffectationSerializer, CongeSerializer, CongeApprobationSerializer,
    PersonnelSerializer, SalarieListSerializer
)
from apps.finance.models import Salarie


class FonctionViewSet(viewsets.ModelViewSet):
    """ViewSet pour les fonctions/postes"""
    queryset = Fonction.objects.all()
    serializer_class = FonctionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter]
    search_fields = ['nom', 'description']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        if not self.request.user.is_superuser:
            queryset = queryset.filter(est_active=True)
        return queryset


class PresenceViewSet(viewsets.ModelViewSet):
    """ViewSet pour les présences/pointages"""
    queryset = Presence.objects.all().select_related('salarie__user', 'enregistre_par')
    permission_classes = [IsHRPermission, IsSelfPointer]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['salarie', 'date', 'statut']
    search_fields = ['salarie__user__first_name', 'salarie__user__last_name']
    ordering = ['-date', '-id']
    
    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return PresenceCreateSerializer
        return PresenceSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        date_from = self.request.query_params.get('date_from')
        date_to = self.request.query_params.get('date_to')
        
        if date_from:
            queryset = queryset.filter(date__gte=date_from)
        if date_to:
            queryset = queryset.filter(date__lte=date_to)
        
        return queryset
    
    @action(detail=False, methods=['get'])
    def aujourdhui(self, request):
        today = date.today()
        presences = self.queryset.filter(date=today)
        serializer = PresenceSerializer(presences, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def pointer(self, request):
        try:
            salarie = Salarie.objects.get(user=request.user)
        except Salarie.DoesNotExist:
            return Response({'error': "Vous n'êtes pas enregistré comme employé."}, status=400)
        
        today = date.today()
        presence = Presence.objects.filter(salarie=salarie, date=today).first()
        
        if presence:
            presence.heure_depart = timezone.now().time()
            presence.save()
            return Response(PresenceSerializer(presence).data)
        else:
            presence = Presence.objects.create(
                salarie=salarie,
                date=today,
                heure_arrivee=timezone.now().time(),
                statut=Presence.StatutPresence.PRESENT,
                enregistre_par=request.user
            )
            return Response(PresenceSerializer(presence).data, status=201)
    
    @action(detail=False, methods=['get'])
    def statistiques(self, request):
        today = date.today()
        month_start = today.replace(day=1)
        
        total = Salarie.objects.count()
        presents = Presence.objects.filter(date=today, statut='present').count()
        absents = Presence.objects.filter(date=today, statut='absent').count()
        en_service = Presence.objects.filter(date=today, statut='mission').count()
        en_conge = Conge.objects.filter(date_debut__lte=today, date_fin__gte=today, statut='approuve').count()
        actifs = Salarie.objects.filter(statut='actif').count()
        nouveaux = Salarie.objects.filter(date_embauche__gte=month_start).count()
        heures_total = Presence.objects.filter(date=today).aggregate(total=Sum('heures_travaillees'))['total'] or 0
        
        effectif_par_poste = Salarie.objects.filter(statut='actif').values('role').annotate(count=Count('id'))
        affectations_actives = Affectation.objects.filter(est_active=True).count()
        
        data = {
            'total_employes': total,
            'employes_presents_aujourdhui': presents,
            'employes_absents': absents,
            'employes_en_service': en_service,
            'heures_travail_total': heures_total,
            'affectations_actives': affectations_actives,
            'nouveaux_employes': nouveaux,
            'effectif_par_poste': list(effectif_par_poste),
        }
        return Response(data)


class AffectationViewSet(viewsets.ModelViewSet):
    """ViewSet pour les affectations"""
    queryset = Affectation.objects.all().select_related(
        'salarie__user', 'stock', 'zone', 'fonction', 'cree_par'
    )
    serializer_class = AffectationSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['salarie', 'stock', 'zone', 'fonction', 'est_active']
    search_fields = ['salarie__user__first_name', 'salarie__user__last_name', 'stock__nom', 'zone__nom']
    ordering = ['-date_debut']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        role = self.request.query_params.get('role')
        if role:
            queryset = queryset.filter(salarie__role=role)
        afficher_toutes = self.request.query_params.get('all')
        if not afficher_toutes:
            queryset = queryset.filter(est_active=True)
        return queryset
    
    @action(detail=False, methods=['get'])
    def par_stock(self, request):
        stock_id = request.query_params.get('stock_id')
        if not stock_id:
            return Response({'error': 'stock_id requis'}, status=400)
        affectations = self.queryset.filter(stock_id=stock_id, est_active=True)
        return Response(AffectationSerializer(affectations, many=True).data)
    
    @action(detail=False, methods=['get'])
    def par_zone(self, request):
        zone_id = self.request.query_params.get('zone_id')
        if not zone_id:
            return Response({'error': 'zone_id requis'}, status=400)
        affectations = self.queryset.filter(zone_id=zone_id, est_active=True)
        return Response(AffectationSerializer(affectations, many=True).data)


class CongeViewSet(viewsets.ModelViewSet):
    """ViewSet pour les congés"""
    queryset = Conge.objects.all().select_related('salarie__user', 'approouve_par', 'cree_par').prefetch_related('approuve_par')
    serializer_class = CongeSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['salarie', 'type_conge', 'statut']
    search_fields = ['salarie__user__first_name', 'salarie__user__last_name']
    ordering = ['-date_debut']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        role = self.request.query_params.get('role')
        if role:
            queryset = queryset.filter(salarie__role=role)
        year = self.request.query_params.get('year')
        if year:
            start_date = date(int(year), 1, 1)
            end_date = date(int(year), 12, 31)
            queryset = queryset.filter(date_debut__gte=start_date, date_debut__lte=end_date)
        return queryset
    
    @action(detail=True, methods=['post'])
    def approuver(self, request, pk=None):
        conge = self.get_object()
        if conge.statut != Conge.StatutConge.EN_ATTENTE:
            return Response({'error': 'Ce congé a déjà été traité.'}, status=400)
        conge.statut = Conge.StatutConge.APPROUVE
        conge.approouve_par = request.user
        conge.save()
        return Response(CongeSerializer(conge).data)
    
    @action(detail=True, methods=['post'])
    def rejeter(self, request, pk=None):
        conge = self.get_object()
        if conge.statut != Conge.StatutConge.EN_ATTENTE:
            return Response({'error': 'Ce congé a déjà été traité.'}, status=400)
        conge.statut = Conge.StatutConge.REJETE
        conge.approouve_par = request.user
        conge.save()
        return Response(CongeSerializer(conge).data)
    
    @action(detail=False, methods=['get'])
    def en_attente(self, request):
        conges = self.queryset.filter(statut=Conge.StatutConge.EN_ATTENTE)
        return Response(CongeSerializer(conges, many=True).data)


class PersonnelViewSet(viewsets.ModelViewSet):
    """ViewSet pour le personnel - utilise Salarie de finance"""
    queryset = Salarie.objects.select_related('user', 'type_contrat').all()
    serializer_class = SalarieListSerializer
    permission_classes = [IsHRPermission]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['role', 'statut']
    search_fields = ['user__first_name', 'user__last_name', 'user__email', 'role']
    ordering = ['-id']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        role = self.request.query_params.get('role')
        if role:
            queryset = queryset.filter(role=role)
        return queryset

    def destroy(self, request, *args, **kwargs):
        """Soft-delete: set statut='licenciement' for Salarie"""
        instance = self.get_object()
        instance.statut = Salarie.Statut.LICENCIEMENT
        instance.save()
        return Response({'message': 'Employé archivé avec succès.'}, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def actifs(self, request):
        salaryes = Salarie.objects.filter(statut=Salarie.Statut.ACTIF).select_related('user', 'type_contrat')
        return Response(SalarieListSerializer(salaryes, many=True).data)
