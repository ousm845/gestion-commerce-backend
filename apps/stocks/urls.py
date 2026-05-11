from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import StockViewSet, StockProduitViewSet

router = DefaultRouter()
router.register('', StockViewSet, basename='stocks')
router.register('produits', StockProduitViewSet, basename='stock-produits')

urlpatterns = [path('', include(router.urls))]
