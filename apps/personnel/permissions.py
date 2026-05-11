from rest_framework.permissions import BasePermission
from apps.finance.models import Salarie
from django.contrib.auth import get_user_model

User = get_user_model()

class IsHRPermission(BasePermission):
    """
    Permission personnalisée pour les actions RH.
    Autorise: superuser OU employé avec role='hr'
    """
    def has_permission(self, request, view):
        if request.user.is_superuser:
            return True
        
        try:
            salarie = Salarie.objects.get(user=request.user)
            return salarie.role == 'hr'  # Assure que finance.Salarie a le champ 'role'
        except Salarie.DoesNotExist:
            return False

class IsSelfPointer(BasePermission):
    """
    Pour l'action 'pointer': seul l'employé peut pointer pour lui-même
    """
    def has_object_permission(self, request, view, obj):
        # Pour pointer(), vérifier que c'est le bon user
        return obj.salarie.user == request.user if hasattr(obj, 'salarie') else True

class IsPersonnelManager(BasePermission):
    """
    Superuser, HR, OU manager de la zone/stock du salarié
    """
    def has_object_permission(self, request, view, obj):
        if request.user.is_superuser:
            return True
        if IsHRPermission().has_permission(request, view):
            return True
        
        # TODO: Logique manager zone/stock si implémenté
        return False

