from rest_framework import serializers
from django.db import transaction
from .models import Vente, LigneVente, Facture, LigneFacture


class LigneVenteSerializer(serializers.ModelSerializer):
    produit_nom = serializers.SerializerMethodField()
    produit_unite = serializers.SerializerMethodField()
    montant_brut = serializers.ReadOnlyField()
    montant_net = serializers.ReadOnlyField()

    class Meta:
        model = LigneVente
        fields = '__all__'

    def get_produit_nom(self, obj):
        return obj.produit.nom if obj.produit else 'N/A'

    def get_produit_unite(self, obj):
        return obj.produit.unite if obj.produit else ''


class LigneVenteCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = LigneVente
        fields = ['produit', 'quantite', 'prix_unitaire', 'remise']


class VenteSerializer(serializers.ModelSerializer):
    lignes = LigneVenteSerializer(many=True, read_only=True)
    client_nom = serializers.SerializerMethodField()
    stock_nom = serializers.SerializerMethodField()
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    montant_restant = serializers.ReadOnlyField()
    cree_par_nom = serializers.SerializerMethodField()
    facture_id = serializers.SerializerMethodField()

    class Meta:
        model = Vente
        fields = '__all__'
        read_only_fields = ['numero', 'montant_total', 'date_vente', 'date_modification', 'cree_par', 'statut']

    def get_client_nom(self, obj):
        return obj.client.nom if obj.client else 'N/A'

    def get_stock_nom(self, obj):
        return obj.stock.nom if obj.stock else 'N/A'

    def get_cree_par_nom(self, obj):
        return obj.cree_par.get_full_name() if obj.cree_par else 'N/A'

    def get_facture_id(self, obj):
        try:
            return obj.facture.id
        except Facture.DoesNotExist:
            return None


class VenteCreateSerializer(serializers.ModelSerializer):
    lignes = LigneVenteCreateSerializer(many=True)

    class Meta:
        model = Vente
        fields = ['client', 'stock', 'mode_paiement', 'montant_paye', 'notes', 'lignes']

    def validate_lignes(self, value):
        if not value:
            raise serializers.ValidationError("Au moins une ligne de vente est requise.")
        return value

    def validate(self, attrs):
        """Valider la disponibilité du stock avant la création"""
        lignes = attrs.get('lignes', [])
        stock = attrs.get('stock')
        
        if not stock:
            raise serializers.ValidationError("Veuillez sélectionner un stock.")
        
        # Vérifier chaque ligne de vente
        erreurs = []
        for idx, ligne in enumerate(lignes):
            produit = ligne.get('produit')
            quantite_demandee = ligne.get('quantite', 0)
            
            if produit and quantite_demandee:
                # Utiliser la nouvelle méthode du modèle Stock
                if not stock.is_produit_available(produit.id, quantite_demandee):
                    quantite_disponible = stock.get_produit_quantite(produit.id)
                    erreurs.append(
                        f"Stock insuffisant pour '{produit.nom}': "
                        f"quantité demandée ({quantite_demandee}), "
                        f"quantité disponible ({quantite_disponible})"
                    )
        
        if erreurs:
            raise serializers.ValidationError(erreurs)
        
        return attrs

    def create(self, validated_data):
        lignes_data = validated_data.pop('lignes')
        montant_paye = validated_data.get('montant_paye', 0)
        
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"=== VENTE CRÉÉE ===")
        logger.error(f"montant_paye reçu: {montant_paye} (type: {type(montant_paye)})")
        logger.error(f"mode_paiement: {validated_data.get('mode_paiement')}")
        logger.error(f"stock: {validated_data.get('stock')}")

        with transaction.atomic():
            from apps.stocks.models import StockProduit

            # Calculer montant total
            montant_total = sum(
                l['quantite'] * l['prix_unitaire'] * (1 - l.get('remise', 0) / 100) 
                for l in lignes_data
            )

            vente = Vente.objects.create(
                **validated_data,
                montant_total=montant_total,
                cree_par=self.context['request'].user
            )

            for ligne_data in lignes_data:
                LigneVente.objects.create(vente=vente, **ligne_data)
                # Déduire du stock
                try:
                    sp = StockProduit.objects.get(stock=vente.stock, produit=ligne_data['produit'])
                    # Double vérification (au cas où)
                    if sp.quantite < ligne_data['quantite']:
                        raise serializers.ValidationError(
                            f"Stock insuffisant pour {ligne_data['produit'].nom}"
                        )
                    sp.quantite -= ligne_data['quantite']
                    sp.save()
                except StockProduit.DoesNotExist:
                    raise serializers.ValidationError(
                        f"Produit non disponible dans ce stock: {ligne_data['produit'].nom}"
                    )

            # Mettre à jour le solde client
            client = vente.client
            client.solde_credit += (montant_total - montant_paye)
            client.save()

            # Mettre à jour la caisse/Orange Money
            # Convertir en nombre pour éviter les problèmes de comparaison
            try:
                montant_paye_numeric = float(montant_paye) if montant_paye else 0
            except (TypeError, ValueError):
                montant_paye_numeric = 0
            
            logger.error(f"montant_paye_numeric: {montant_paye_numeric}")
            
            if montant_paye_numeric > 0:
                self._enregistrer_paiement(vente, montant_paye_numeric)

        return vente

    def _enregistrer_paiement(self, vente, montant):
        from apps.finance.models import Caisse, MouvementFinancier
        from decimal import Decimal
        
        montant = Decimal(str(montant))
        mode = vente.mode_paiement
        
        # Obtenir la caisse associée au stock
        caisse = vente.stock.caisses.filter(is_active=True).first()
        
        # Si pas de caisse active, en créer une automatiquement
        if not caisse:
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"Pas de caisse active pour le stock {vente.stock.nom} - création automatique")
            caisse = Caisse.objects.create(
                stock=vente.stock,
                nom='Caisse Principale',
                is_active=True,
                solde_especes=0,
                solde_orange_money=0,
                solde_wave=0,
                solde_carte=0
            )
            logger.warning(f"Caisse créée: {caisse.nom} pour stock {vente.stock.nom}")
        
        import logging
        logger = logging.getLogger(__name__)
        logger.warning(f"Enregistrement paiement: vente={vente.numero}, montant={montant}, mode={mode}, caisse={caisse.nom}")
        
        if mode == 'espece':
            if caisse:
                caisse.solde_especes += montant
                caisse.save()
                # Enregistrer le mouvement financier
                MouvementFinancier.objects.create(
                    type='entree',
                    source='vente',
                    montant=montant,
                    description=f"Vente {vente.numero} - Paiement espèces",
                    caisse=caisse
                )
        elif mode == 'orange_money':
            if caisse:
                caisse.solde_orange_money += montant
                caisse.save()
                MouvementFinancier.objects.create(
                    type='entree',
                    source='vente',
                    montant=montant,
                    description=f"Vente {vente.numero} - Paiement Orange Money",
                    caisse=caisse
                )
        elif mode == 'wave':
            if caisse:
                caisse.solde_wave += montant
                caisse.save()
                MouvementFinancier.objects.create(
                    type='entree',
                    source='vente',
                    montant=montant,
                    description=f"Vente {vente.numero} - Paiement Wave",
                    caisse=caisse
                )
        elif mode == 'carte':
            if caisse:
                caisse.solde_carte += montant
                caisse.save()
                MouvementFinancier.objects.create(
                    type='entree',
                    source='vente',
                    montant=montant,
                    description=f"Vente {vente.numero} - Paiement Carte",
                    caisse=caisse
                )
        elif mode == 'mixte':
            # Pour paiement mixte, on divise le montant (50% espèces, 50% OM)
            half = montant / 2
            if caisse:
                caisse.solde_especes += half
                caisse.solde_orange_money += half
                caisse.save()
                MouvementFinancier.objects.create(
                    type='entree',
                    source='vente',
                    montant=montant,
                    description=f"Vente {vente.numero} - Paiement Mixte",
                    caisse=caisse
                )


# ========== FACTURE SERIALIZERS ==========

class LigneFactureSerializer(serializers.ModelSerializer):
    class Meta:
        model = LigneFacture
        fields = '__all__'


class FactureSerializer(serializers.ModelSerializer):
    lignes = LigneFactureSerializer(many=True, read_only=True)
    vente_numero = serializers.SerializerMethodField()
    client_nom = serializers.SerializerMethodField()
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)

    class Meta:
        model = Facture
        fields = '__all__'

    def get_vente_numero(self, obj):
        return obj.vente.numero if obj.vente else 'N/A'

    def get_client_nom(self, obj):
        return obj.vente.client.nom if obj.vente and obj.vente.client else 'N/A'


class FactureCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Facture
        fields = ['vente', 'client_nif', 'client_stat', 'notes']

    def create(self, validated_data):
        vente = validated_data['vente']
        
        # Créer la facture
        facture = Facture.objects.create(**validated_data)
        
        # Créer les lignes de facture depuis les lignes de vente
        for ligne_vente in vente.lignes.all():
            # Utiliser reference au lieu de code
            ref = ''
            try:
                ref = ligne_vente.produit.reference or ''
            except:
                pass
                
            LigneFacture.objects.create(
                facture=facture,
                produit_nom=ligne_vente.produit.nom,
                produit_reference=ref,
                quantite=ligne_vente.quantite,
                unite=ligne_vente.produit.unite or '',
                prix_unitaire=ligne_vente.prix_unitaire,
                remise=ligne_vente.remise,
                montant_brut=ligne_vente.montant_brut,
                montant_net=ligne_vente.montant_net
            )
        
        # Sauvegarder pour calculer les totaux
        facture.save()
        
        return facture
