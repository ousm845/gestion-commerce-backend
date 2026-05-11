from django.urls import path
from .views import VenteViewSet, FactureViewSet

urlpatterns = [
    # Ventes
    path('', VenteViewSet.as_view({'get': 'list', 'post': 'create'}), name='ventes-list'),
    path('<int:pk>/', VenteViewSet.as_view({'get': 'retrieve', 'put': 'update', 'patch': 'partial_update', 'delete': 'destroy'}), name='ventes-detail'),
    path('<int:pk>/payer/', VenteViewSet.as_view({'post': 'payer'}), name='ventes-payer'),
    path('<int:pk>/generer_facture/', VenteViewSet.as_view({'post': 'generer_facture'}), name='ventes-generer-facture'),
    path('<int:pk>/telecharger_facture/', VenteViewSet.as_view({'get': 'telecharger_facture'}), name='ventes-telecharger-facture'),
    path('stats/', VenteViewSet.as_view({'get': 'stats'}), name='ventes-stats'),
    
    # Factures
    path('factures/', FactureViewSet.as_view({'get': 'list', 'post': 'create'}), name='factures-list'),
    path('factures/<int:pk>/', FactureViewSet.as_view({'get': 'retrieve', 'put': 'update', 'patch': 'partial_update', 'delete': 'destroy'}), name='factures-detail'),
    path('factures/<int:pk>/telecharger/', FactureViewSet.as_view({'get': 'telecharger'}), name='factures-telecharger'),
    path('factures/non_reglees/', FactureViewSet.as_view({'get': 'non_reglees'}), name='factures-non-reglees'),
]
