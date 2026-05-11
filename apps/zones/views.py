from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from .models import Zone
from .serializers import ZoneSerializer


class ZoneViewSet(viewsets.ModelViewSet):
    queryset = Zone.objects.all().select_related('responsable').prefetch_related('stocks')
    serializer_class = ZoneSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['is_active']
    search_fields = ['nom', 'description']
    ordering_fields = ['nom', 'date_creation']

    @action(detail=True, methods=['get'])
    def stocks(self, request, pk=None):
        from apps.stocks.serializers import StockSerializer
        zone = self.get_object()
        stocks = zone.stocks.all()
        return Response(StockSerializer(stocks, many=True).data)
