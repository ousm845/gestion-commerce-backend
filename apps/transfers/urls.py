from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TransfertViewSet

router = DefaultRouter()
router.register('', TransfertViewSet, basename='transferts')
urlpatterns = [path('', include(router.urls))]
