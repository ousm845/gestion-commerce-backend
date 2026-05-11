from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProduitViewSet, CategorieViewSet, FournisseurViewSet, ClientViewSet

router = DefaultRouter()
router.register('categories', CategorieViewSet, basename='categories')
router.register('fournisseurs', FournisseurViewSet, basename='fournisseurs')
router.register('clients', ClientViewSet, basename='clients')
router.register('', ProduitViewSet, basename='produits')

urlpatterns = [path('', include(router.urls))]
