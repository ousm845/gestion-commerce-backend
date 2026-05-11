from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    FonctionViewSet, PresenceViewSet, AffectationViewSet,
    CongeViewSet, PersonnelViewSet
)

router = DefaultRouter()
router.register(r'fonctions', FonctionViewSet)
router.register(r'presences', PresenceViewSet)
router.register(r'affectations', AffectationViewSet)
router.register(r'conges', CongeViewSet)
router.register(r'personnel', PersonnelViewSet, basename='personnel')

urlpatterns = [
    path('', include(router.urls)),
]

