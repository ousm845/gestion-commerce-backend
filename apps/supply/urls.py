from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CommandeFournisseurViewSet

router = DefaultRouter()
router.register('', CommandeFournisseurViewSet, basename='commandes')

urlpatterns = [path('', include(router.urls))]
