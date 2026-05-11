from rest_framework import serializers
from django.db.models import Sum
from .models import (
    Caisse, CompteOrangeMoney, Depense, MouvementFinancier,
    TypeContrat, Salarie, BulletinPaie,
    CompteComptable, Journal, EcritureComptable, LigneEcriture
)
from apps.users.models import User


class CaisseSerializer(serializers.ModelSerializer):
    stock_nom = serializers.SerializerMethodField()
    solde = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)

    class Meta:
        model = Caisse
        fields = '__all__'
        read_only_fields = ['date_creation', 'solde']

    def get_stock_nom(self, obj):
        return obj.stock.nom if obj.stock else ''


class CompteOrangeMoneySerializer(serializers.ModelSerializer):
    stock_nom = serializers.CharField(source='stock.nom', read_only=True)

    class Meta:
        model = CompteOrangeMoney
        fields = '__all__'
        read_only_fields = ['date_creation']


class DepenseSerializer(serializers.ModelSerializer):
    cree_par_nom = serializers.CharField(source='cree_par.get_full_name', read_only=True)
    categorie_display = serializers.CharField(source='get_categorie_display', read_only=True)
    source_display = serializers.CharField(source='get_source_display', read_only=True)
    caisse_nom = serializers.CharField(source='caisse.nom', read_only=True, default='')
    compte_om_nom = serializers.CharField(source='compte_om.nom', read_only=True, default='')

    class Meta:
        model = Depense
        fields = '__all__'
        read_only_fields = ['date_creation', 'cree_par']

    def to_internal_value(self, data):
        # Convert string IDs to actual objects
        internal = super().to_internal_value(data)
        
        # Handle caisse field - convert string ID to Caisse object
        if 'caisse' in internal and internal['caisse']:
            if isinstance(internal['caisse'], str) and internal['caisse']:
                try:
                    internal['caisse'] = Caisse.objects.get(id=int(internal['caisse']))
                except (ValueError, Caisse.DoesNotExist):
                    pass
        
        # Handle compte_om field - convert string ID to CompteOrangeMoney object
        if 'compte_om' in internal and internal['compte_om']:
            if isinstance(internal['compte_om'], str) and internal['compte_om']:
                try:
                    internal['compte_om'] = CompteOrangeMoney.objects.get(id=int(internal['compte_om']))
                except (ValueError, CompteOrangeMoney.DoesNotExist):
                    pass
        
        return internal


class MouvementFinancierSerializer(serializers.ModelSerializer):
    class Meta:
        model = MouvementFinancier
        fields = '__all__'
        read_only_fields = ['date_mouvement']


# ========== PAIE / SALAIRES ==========

class TypeContratSerializer(serializers.ModelSerializer):
    class Meta:
        model = TypeContrat
        fields = '__all__'




class SalarieSerializer(serializers.ModelSerializer):
    user_nom = serializers.CharField(source='user.get_full_name', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    user_telephone = serializers.CharField(source='user.telephone', read_only=True)
    type_contrat_nom = serializers.SerializerMethodField()
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    
    # Use PrimaryKeyRelatedField to automatically handle ID to object conversion
    user = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        required=True,
        allow_null=False
    )
    type_contrat = serializers.PrimaryKeyRelatedField(
        queryset=TypeContrat.objects.all(),
        required=False,
        allow_null=True
    )

    class Meta:
        model = Salarie
        fields = ['id', 'user', 'user_nom', 'user_email', 'user_telephone', 
                  'type_contrat', 'type_contrat_nom', 'role', 'role_display',
                  'numero_permis', 'categories_permis', 'date_expiration_permis', 'is_disponible',
                  'numero_caisse',
                  'date_embauche', 'salaire_base', 'avantages', 'numero_cnps', 
                  'numero_carte_identite', 'banque', 'numero_compte', 
                  'statut', 'statut_display', 'date_creation', 'date_modification']
        read_only_fields = ['date_creation', 'date_modification', 'statut_display', 'role_display', 
                           'user_nom', 'user_email', 'user_telephone', 'type_contrat_nom']

    def get_type_contrat_nom(self, obj):
        return obj.type_contrat.nom if obj.type_contrat else None


class SalarieCreateSerializer(serializers.Serializer):
    """Serializer pour créer un salarié avec son utilisateur en une seule opération"""
    # Informations utilisateur
    nom = serializers.CharField(required=True, max_length=30)
    prenom = serializers.CharField(required=True, max_length=150)
    email = serializers.EmailField(required=False, allow_blank=True)
    telephone = serializers.CharField(required=False, max_length=20, allow_blank=True)
    
    # Rôle du salarié
    role = serializers.ChoiceField(
        choices=Salarie.Role.choices,
        default=Salarie.Role.AUTRE
    )
    
    # Informations spécifique au rôle - Permis pour chauffeur
    numero_permis = serializers.CharField(required=False, allow_blank=True, default='')
    categories_permis = serializers.CharField(required=False, allow_blank=True, default='')
    date_expiration_permis = serializers.DateField(required=False, allow_null=True)
    
    # Informations spécifique au rôle - Caisse pour caissier
    numero_caisse = serializers.CharField(required=False, allow_blank=True, default='')
    
    # Informations salarié
    date_embauche = serializers.DateField(required=True)
    salaire_base = serializers.DecimalField(max_digits=12, decimal_places=2, required=True)
    type_contrat = serializers.PrimaryKeyRelatedField(
        queryset=TypeContrat.objects.all(),
        required=False,
        allow_null=True
    )
    avantages = serializers.CharField(required=False, allow_blank=True, default='')
    numero_cnps = serializers.CharField(required=False, allow_blank=True, default='')
    numero_carte_identite = serializers.CharField(required=False, allow_blank=True, default='')
    banque = serializers.CharField(required=False, allow_blank=True, default='')
    numero_compte = serializers.CharField(required=False, allow_blank=True, default='')

    def create(self, validated_data):
        # Extraire les données utilisateur
        nom = validated_data.pop('nom')
        prenom = validated_data.pop('prenom')
        email = validated_data.pop('email', '')
        telephone = validated_data.pop('telephone', '')
        
        # Valider et nettoyer l'email
        if not email or email.strip() == '':
            # Générer un email par défaut
            base_username = f"{nom.lower()}.{prenom.lower()}"
            email = f"{base_username}@gestioncommerce.local"
        
        # Vérifier si l'email existe déjà
        if User.objects.filter(email__iexact=email).exists():
            # Ajouter un suffixe numérique
            base_email = email.split('@')[0]
            counter = 1
            while User.objects.filter(email__iexact=email).exists():
                email = f"{base_email}{counter}@gestioncommerce.local"
                counter += 1
        
        # Générer un username unique
        base_username = f"{nom.lower()}.{prenom.lower()}"
        username = base_username
        counter = 1
        while User.objects.filter(username=username).exists():
            username = f"{base_username}{counter}"
            counter += 1
        
        # Générer un mot de passe par défaut
        import uuid
        default_password = str(uuid.uuid4())[:8]
        
        # Créer l'utilisateur
        user = User.objects.create_user(
            username=username,
            email=email,
            first_name=prenom,
            last_name=nom,
            telephone=telephone,
            password=default_password,
            role=User.Role.GESTIONNAIRE  # Par défaut
        )
        
        # Créer le salarié
        salarie = Salarie.objects.create(
            user=user,
            **validated_data
        )
        
        return salarie
    
    def to_representation(self, instance):
        return SalarieSerializer(instance).data


class LigneEcritureSerializer(serializers.ModelSerializer):
    compte_numero = serializers.CharField(source='compte.numero', read_only=True)
    compte_nom = serializers.CharField(source='compte.nom', read_only=True)

    class Meta:
        model = LigneEcriture
        fields = '__all__'


class EcritureComptableSerializer(serializers.ModelSerializer):
    journal_code = serializers.CharField(source='journal.code', read_only=True)
    journal_nom = serializers.CharField(source='journal.nom', read_only=True)
    cree_par_nom = serializers.CharField(source='cree_par.get_full_name', read_only=True)
    valide_par_nom = serializers.CharField(source='valide_par.get_full_name', read_only=True)
    total_debit = serializers.SerializerMethodField()
    total_credit = serializers.SerializerMethodField()
    lignes = LigneEcritureSerializer(many=True, read_only=True)

    class Meta:
        model = EcritureComptable
        fields = '__all__'
        read_only_fields = ['date_creation']

    def get_total_debit(self, obj):
        return sum(l.montant for l in obj.lignes.filter(type_ligne='debit'))
    
    def get_total_credit(self, obj):
        return sum(l.montant for l in obj.lignes.filter(type_ligne='credit'))


class JournalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Journal
        fields = '__all__'


class CompteComptableSerializer(serializers.ModelSerializer):
    compte_parent_numero = serializers.CharField(source='compte_parent.numero', read_only=True)
    nature_display = serializers.CharField(source='get_nature_display', read_only=True)
    solde = serializers.SerializerMethodField()

    class Meta:
        model = CompteComptable
        fields = '__all__'
        read_only_fields = ['date_creation']

    def get_solde(self, obj):
        return obj.solde


class BulletinPaieSerializer(serializers.ModelSerializer):
    salarie_nom = serializers.CharField(source='salarie.user.get_full_name', read_only=True)
    salarie_fonction = serializers.CharField(source='salarie.user.get_short_name', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    source_paiement_nom = serializers.CharField(source='source_paiement.nom', read_only=True)
    cree_par_nom = serializers.CharField(source='cree_par.get_full_name', read_only=True)
    salaire_brut = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = BulletinPaie
        fields = '__all__'
        read_only_fields = ['date_creation', 'salaire_brut']


class BulletinPaieCreateSerializer(serializers.ModelSerializer):
    # Use PrimaryKeyRelatedField to automatically handle ID to object conversion
    salarie = serializers.PrimaryKeyRelatedField(
        queryset=Salarie.objects.all(),
        required=True
    )
    source_paiement = serializers.PrimaryKeyRelatedField(
        queryset=Caisse.objects.all(),
        required=False,
        allow_null=True
    )
    compte_om = serializers.PrimaryKeyRelatedField(
        queryset=CompteOrangeMoney.objects.all(),
        required=False,
        allow_null=True
    )

    class Meta:
        model = BulletinPaie
        fields = '__all__'
        extra_kwargs = {
            'net_a_payer': {'required': False, 'allow_null': True},
            'salaire_brut': {'required': False, 'allow_null': True},
            'cree_par': {'required': False}
        }

    def to_internal_value(self, data):
        """Convert string IDs to proper types before validation"""
        from decimal import Decimal
        
        # Make a copy to avoid modifying the original
        data = data.copy()
        
        # Remove fields that should not be sent by the client
        # They will be set automatically by the view/model
        fields_to_remove = ['salaire_brut', 'net_a_payer', 'cree_par', 'statut', 'date_creation', 'id']
        for field in fields_to_remove:
            if field in data:
                del data[field]
        
        # Convert numeric fields that might come as strings
        numeric_fields = [
            'salaire_base', 'heures_supplementaires', 'taux_heure_sup', 'prime',
            'prime_anciennete', 'indemnite_transport', 'indemnite_logement',
            'cnps_employee', 'impots_salaire', 'autres_retenues'
        ]
        
        for field in numeric_fields:
            if field in data and data[field]:
                try:
                    if isinstance(data[field], str):
                        data[field] = data[field].replace(',', '.')
                    data[field] = Decimal(str(data[field]))
                except (ValueError, TypeError):
                    pass
        
        # Convert date fields that might come with time component
        date_fields = ['periode_debut', 'periode_fin', 'date_paie']
        for field in date_fields:
            if field in data and data[field]:
                if isinstance(data[field], str) and 'T' in data[field]:
                    data[field] = data[field].split('T')[0]
        
        return super().to_internal_value(data)

    def create(self, validated_data):
        # cree_par is passed by the view via perform_create
        # Don't remove it - let it pass through to the model
        return super().create(validated_data)
    
    def update(self, instance, validated_data):
        # cree_par should not be modified during update
        validated_data.pop('cree_par', None)
        return super().update(instance, validated_data)
