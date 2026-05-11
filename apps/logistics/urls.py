from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import EnginViewSet, ChauffeurViewSet, SortieEnginViewSet, MaintenanceViewSet

router = DefaultRouter()
router.register('engins', EnginViewSet, basename='engins')
router.register('chauffeurs', ChauffeurViewSet, basename='chauffeurs')
router.register('sorties', SortieEnginViewSet, basename='sorties')
router.register('maintenances', MaintenanceViewSet, basename='maintenances')

urlpatterns = [path('', include(router.urls))]
