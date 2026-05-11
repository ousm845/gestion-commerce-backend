from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.db.models import Sum
from .models import Engin, Chauffeur, SortieEngin, Maintenance
from .serializers import EnginSerializer, ChauffeurSerializer, SortieEnginSerializer, MaintenanceSerializer
from apps.finance.models import Salarie


class EnginViewSet(viewsets.ModelViewSet):
    queryset = Engin.objects.all().select_related('stock_affecte')
    serializer_class = EnginSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['type', 'statut', 'stock_affecte']
    search_fields = ['immatriculation', 'marque', 'modele']

    @action(detail=False, methods=['get'])
    def stats(self, request):
        return Response({
            'total': Engin.objects.count(),
            'disponibles': Engin.objects.filter(statut='disponible').count(),
            'en_service': Engin.objects.filter(statut='en_service').count(),
            'en_panne': Engin.objects.filter(statut='en_panne').count(),
            'en_maintenance': Engin.objects.filter(statut='maintenance').count(),
        })


class ChauffeurViewSet(viewsets.ModelViewSet):
    queryset = Chauffeur.objects.all().select_related('user')
    serializer_class = ChauffeurSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['is_disponible']


class SortieEnginViewSet(viewsets.ModelViewSet):
    queryset = SortieEngin.objects.all().select_related('engin', 'chauffeur__user', 'cree_par')
    serializer_class = SortieEnginSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['statut', 'engin', 'chauffeur']
    search_fields = ['destination', 'motif']
    ordering = ['-date_depart']

    @action(detail=False, methods=['get'])
    def chauffeurs(self, request):
        """Retourne la liste des salariés avec le rôle chauffeur"""
        # Utiliser les salariés avec le rôle chauffeur
        salaries = Salarie.objects.filter(role='chauffeur', statut='actif').select_related('user')
        data = [
            {
                'id': s.id, 
                'nom_complet': s.user.get_full_name() or s.user.username,
                'numero_permis': s.numero_permis,
                'categories_permis': s.categories_permis,
                'is_disponible': s.is_disponible,
            } 
            for s in salaries
        ]
        return Response(data)

    def perform_create(self, serializer):
        sortie = serializer.save(cree_par=self.request.user)
        sortie.engin.statut = 'en_service'
        sortie.engin.save()
        # Mettre à jour le statut du chauffeur
        if hasattr(sortie.chauffeur, 'is_disponible'):
            sortie.chauffeur.is_disponible = False
            sortie.chauffeur.save()

    @action(detail=True, methods=['post'])
    def retour(self, request, pk=None):
        sortie = self.get_object()
        km_retour = int(request.data.get('kilometrage_retour', getattr(sortie, 'kilometrage_depart', 0) or 0))
        from django.utils import timezone
        sortie.date_retour_reelle = timezone.now()
        sortie.kilometrage_retour = km_retour
        sortie.statut = SortieEngin.Statut.TERMINEE
        sortie.save()
        sortie.engin.statut = Engin.Statut.DISPONIBLE
        sortie.engin.kilometrage = km_retour
        sortie.engin.save()
        # Remettre le chauffeur disponible
        if hasattr(sortie.chauffeur, 'is_disponible'):
            sortie.chauffeur.is_disponible = True
            sortie.chauffeur.save()
        return Response(SortieEnginSerializer(sortie).data)


class MaintenanceViewSet(viewsets.ModelViewSet):
    queryset = Maintenance.objects.all().select_related('engin', 'cree_par')
    serializer_class = MaintenanceSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['type', 'statut', 'engin']
    search_fields = ['description', 'prestataire']
    ordering = ['-date_planifiee']

    def perform_create(self, serializer):
        maintenance = serializer.save(cree_par=self.request.user)
        maintenance.engin.statut = 'maintenance'
        maintenance.engin.save()

    @action(detail=True, methods=['post'])
    def terminer(self, request, pk=None):
        maintenance = self.get_object()
        from django.utils import timezone
        maintenance.statut = Maintenance.Statut.TERMINEE
        maintenance.date_fin = timezone.now()
        maintenance.notes = request.data.get('notes', maintenance.notes)
        maintenance.pieces_changees = request.data.get('pieces_changees', maintenance.pieces_changees)
        maintenance.cout = request.data.get('cout', maintenance.cout)
        maintenance.save()
        maintenance.engin.statut = 'disponible'
        maintenance.engin.save()
        return Response(MaintenanceSerializer(maintenance).data)

    @action(detail=False, methods=['get'])
    def stats(self, request):
        return Response({
            'total': Maintenance.objects.count(),
            'cout_total': Maintenance.objects.filter(statut='terminee').aggregate(c=Sum('cout'))['c'] or 0,
            'planifiees': Maintenance.objects.filter(statut='planifiee').count(),
            'en_cours': Maintenance.objects.filter(statut='en_cours').count(),
        })
