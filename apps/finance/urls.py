from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CaisseViewSet, CompteOrangeMoneyViewSet, DepenseViewSet, MouvementFinancierViewSet,
    TableauBordComptableViewSet,
    TypeContratViewSet, SalarieViewSet, BulletinPaieViewSet,
    CompteComptableViewSet, JournalViewSet, EcritureComptableViewSet, LigneEcritureViewSet
)

router = DefaultRouter()

# Caisses et Comptes
router.register('caisses', CaisseViewSet, basename='caisses')
router.register('orange-money', CompteOrangeMoneyViewSet, basename='orange-money')
router.register('depenses', DepenseViewSet, basename='depenses')
router.register('mouvements', MouvementFinancierViewSet, basename='mouvements')

# Tableau de bord comptable
router.register('tableau-bord', TableauBordComptableViewSet, basename='tableau-bord')

# Paie / Salaires
router.register('types-contrat', TypeContratViewSet, basename='types-contrat')
router.register('salaries', SalarieViewSet, basename='salaries')
router.register('bulletins-paie', BulletinPaieViewSet, basename='bulletins-paie')

# Comptabilité
router.register('comptes-comptables', CompteComptableViewSet, basename='comptes-comptables')
router.register('journaux', JournalViewSet, basename='journaux')
router.register('ecritures', EcritureComptableViewSet, basename='ecritures')
router.register('lignes-ecritures', LigneEcritureViewSet, basename='lignes-ecritures')

urlpatterns = [path('', include(router.urls))]
