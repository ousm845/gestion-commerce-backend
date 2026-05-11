from rest_framework import serializers
from .models import Zone


class ZoneSerializer(serializers.ModelSerializer):
    nombre_stocks = serializers.ReadOnlyField()
    responsable_nom = serializers.CharField(source='responsable.get_full_name', read_only=True)

    class Meta:
        model = Zone
        fields = '__all__'
        read_only_fields = ['date_creation', 'date_modification']
