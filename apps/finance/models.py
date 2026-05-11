from django.db import models
from django.db.models import Sum
from decimal import Decimal


class Caisse(models.Model):
    nom = models.CharField(max_length=100, default='Caisse Principale')
    stock = models.ForeignKey('stocks.Stock', on_delete=models.CASCADE, related_name='caisses')
    
    # Soldes par moyen de paiement
    solde_especes = models.DecimalField(max_digits=14, decimal_places=2, default=0, verbose_name="Espèces")
    solde_orange_money = models.DecimalField(max_digits=14, decimal_places=2, default=0, verbose_name="Orange Money")
    solde_wave = models.DecimalField(max_digits=14, decimal_places=2, default=0, verbose_name="Wave")
    solde_carte = models.DecimalField(max_digits=14, decimal_places=2, default=0, verbose_name="Carte")
    
    # Soldes d'ouverture et fermeture de journée
    solde_ouverture = models.DecimalField(max_digits=14, decimal_places=2, default=0, verbose_name="Solde d'ouverture")
    solde_fermeture = models.DecimalField(max_digits=14, decimal_places=2, default=0, verbose_name="Solde de fermeture")
    
    # Solde total calculé automatiquement
    is_active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Caisse'
        verbose_name_plural = 'Caisses'

    def __str__(self):
        return f"Caisse {self.nom} - {self.stock.nom}"

    @property
    def solde(self):
        """Retourne le solde total (somme de tous les moyens de paiement)"""
        return self.solde_especes + self.solde_orange_money + self.solde_wave + self.solde_carte


class CompteOrangeMoney(models.Model):
    nom = models.CharField(max_length=100, default='Orange Money')
    numero = models.CharField(max_length=20)
    stock = models.ForeignKey('stocks.Stock', on_delete=models.CASCADE, related_name='comptes_orange_money')
    solde = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Compte Orange Money'
        verbose_name_plural = 'Comptes Orange Money'

    def __str__(self):
        return f"OM {self.numero} - {self.stock.nom}"


class Depense(models.Model):
    class Source(models.TextChoices):
        CAISSE = 'caisse', 'Caisse'
        ORANGE_MONEY = 'orange_money', 'Orange Money'

    class Categorie(models.TextChoices):
        SALAIRE = 'salaire', 'Salaire'
        CARBURANT = 'carburant', 'Carburant'
        MAINTENANCE = 'maintenance', 'Maintenance'
        LOYER = 'loyer', 'Loyer'
        FOURNITURES = 'fournitures', 'Fournitures'
        TRANSPORT = 'transport', 'Transport'
        AUTRE = 'autre', 'Autre'

    libelle = models.CharField(max_length=200)
    categorie = models.CharField(max_length=20, choices=Categorie.choices, default=Categorie.AUTRE)
    montant = models.DecimalField(max_digits=12, decimal_places=2)
    source = models.CharField(max_length=20, choices=Source.choices)
    caisse = models.ForeignKey(Caisse, null=True, blank=True, on_delete=models.SET_NULL, related_name='depenses')
    compte_om = models.ForeignKey(CompteOrangeMoney, null=True, blank=True, on_delete=models.SET_NULL, related_name='depenses')
    description = models.TextField(blank=True)
    justificatif = models.FileField(upload_to='depenses/', null=True, blank=True)
    cree_par = models.ForeignKey('users.User', on_delete=models.PROTECT, related_name='depenses_creees')
    date_depense = models.DateField()
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Depense'
        verbose_name_plural = 'Depenses'
        ordering = ['-date_depense']

    def __str__(self):
        return f"{self.libelle} - {self.montant} FCA"


class MouvementFinancier(models.Model):
    class Type(models.TextChoices):
        ENTREE = 'entree', 'Entree'
        SORTIE = 'sortie', 'Sortie'

    class Source(models.TextChoices):
        VENTE = 'vente', 'Vente'
        DEPENSE = 'depense', 'Depense'
        APPROVISIONNEMENT = 'approvisionnement', 'Approvisionnement'
        AJUSTEMENT = 'ajustement', 'Ajustement'
        PAIE = 'paie', 'Paie'

    type = models.CharField(max_length=10, choices=Type.choices)
    source = models.CharField(max_length=20, choices=Source.choices)
    montant = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.TextField(blank=True)
    caisse = models.ForeignKey(Caisse, null=True, blank=True, on_delete=models.SET_NULL)
    compte_om = models.ForeignKey(CompteOrangeMoney, null=True, blank=True, on_delete=models.SET_NULL)
    date_mouvement = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Mouvement Financier'
        verbose_name_plural = 'Mouvements Financiers'
        ordering = ['-date_mouvement']

    def __str__(self):
        return f"{self.get_type_display()} {self.montant} - {self.source}"


# ========== PAIE / SALAIRES ==========

class TypeContrat(models.Model):
    nom = models.CharField(max_length=100)
    duree_essai_jours = models.IntegerField(default=0)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Type de Contrat'
        verbose_name_plural = 'Types de Contrat'
        ordering = ['nom']

    def __str__(self):
        return self.nom


class Salarie(models.Model):
    class Statut(models.TextChoices):
        ACTIF = 'actif', 'Actif'
        CONGE = 'conge', 'En Conge'
        LICENCIEMENT = 'licenciement', 'Licencie'
        DEMISSION = 'demission', 'Demission'

    class Role(models.TextChoices):
        CHAUFFEUR = 'chauffeur', 'Chauffeur'
        CAISSIER = 'caissier', 'Caissier'
        RESPONSABLE = 'responsable', 'Responsable'
        VENDEUR = 'vendeur', 'Vendeur'
        MAGASINIER = 'magasinier', 'Magasinier'
        SECRETAIRE = 'secretaire', 'Secrétaire'
        DIRECTEUR = 'directeur', 'Directeur'
        AUTRE = 'autre', 'Autre'

    user = models.OneToOneField('users.User', on_delete=models.CASCADE, related_name='salarie')
    type_contrat = models.ForeignKey(TypeContrat, on_delete=models.PROTECT, related_name='salaries', null=True, blank=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.AUTRE, verbose_name='Rôle')
    
    # Champs spécifiques pour le rôle
    # Pour chauffeur
    numero_permis = models.CharField(max_length=50, blank=True, verbose_name='Numéro de permis')
    categories_permis = models.CharField(max_length=20, blank=True, verbose_name='Catégories de permis')
    date_expiration_permis = models.DateField(null=True, blank=True, verbose_name='Expiration permis')
    is_disponible = models.BooleanField(default=True, verbose_name='Disponible')
    
    # Pour caissier
    numero_caisse = models.CharField(max_length=50, blank=True, verbose_name='Numéro de caisse')
    
    # Infos embauche et salaire
    date_embauche = models.DateField()
    salaire_base = models.DecimalField(max_digits=12, decimal_places=2)
    avantages = models.TextField(blank=True, help_text="Avantages en nature")
    numero_cnps = models.CharField(max_length=50, blank=True)
    numero_carte_identite = models.CharField(max_length=50, blank=True)
    banque = models.CharField(max_length=100, blank=True)
    numero_compte = models.CharField(max_length=50, blank=True)
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.ACTIF)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Salarie'
        verbose_name_plural = 'Salaries'
        ordering = ['-date_creation']

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.salaire_base} FCA"


class BulletinPaie(models.Model):
    salarie = models.ForeignKey(Salarie, on_delete=models.CASCADE, related_name='bulletins')
    periode_debut = models.DateField()
    periode_fin = models.DateField()
    date_paie = models.DateField()
    salaire_base = models.DecimalField(max_digits=12, decimal_places=2)
    heures_supplementaires = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    taux_heure_sup = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    prime = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    prime_anciennete = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    indemnite_transport = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    indemnite_logement = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    salaire_brut = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    cnps_employee = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    impots_salaire = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    autres_retenues = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    net_a_payer = models.DecimalField(max_digits=12, decimal_places=2)

    class StatutPaie(models.TextChoices):
        BROUILLON = 'brouillon', 'Brouillon'
        VALIDE = 'valide', 'Valide'
        PAYE = 'paye', 'Paye'

    statut = models.CharField(max_length=20, choices=StatutPaie.choices, default=StatutPaie.BROUILLON)
    source_paiement = models.ForeignKey(Caisse, null=True, blank=True, on_delete=models.SET_NULL, related_name='paies')
    compte_om = models.ForeignKey(CompteOrangeMoney, null=True, blank=True, on_delete=models.SET_NULL, related_name='paies')
    cree_par = models.ForeignKey('users.User', on_delete=models.PROTECT, related_name='bulletins_creees')
    notes = models.TextField(blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Bulletin de Paie'
        verbose_name_plural = 'Bulletins de Paie'
        ordering = ['-periode_fin']
        unique_together = ['salarie', 'periode_debut', 'periode_fin']

    def __str__(self):
        return f"Bulletin {self.salarie.user.get_full_name()} - {self.periode_fin}"

    def save(self, *args, **kwargs):
        heures_sup_montant = self.heures_supplementaires * self.taux_heure_sup
        self.salaire_brut = (self.salaire_base + heures_sup_montant + self.prime + 
                           self.prime_anciennete + self.indemnite_transport + self.indemnite_logement)
        if not self.cnps_employee:
            self.cnps_employee = self.salaire_brut * Decimal('0.056')
        total_retenues = self.cnps_employee + self.impots_salaire + self.autres_retenues
        self.net_a_payer = self.salaire_brut - total_retenues
        super().save(*args, **kwargs)


# ========== COMPTABILITE ==========

class CompteComptable(models.Model):
    class Nature(models.TextChoices):
        ACTIF = 'actif', 'Actif'
        PASSIF = 'passif', 'Passif'
        CHARGE = 'charge', 'Charge'
        PRODUIT = 'produit', 'Produit'

    numero = models.CharField(max_length=20, unique=True)
    nom = models.CharField(max_length=200)
    nature = models.CharField(max_length=10, choices=Nature.choices)
    compte_parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL, related_name='sous_comptes')
    is_active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Compte Comptable'
        verbose_name_plural = 'Plan Comptable'
        ordering = ['numero']

    def __str__(self):
        return f"{self.numero} - {self.nom}"

    @property
    def ecritures_as_debit(self):
        return self.ecritures.filter(type_ligne='debit')
    
    @property
    def ecritures_as_credit(self):
        return self.ecritures.filter(type_ligne='credit')

    @property
    def solde(self):
        debits = self.ecritures_as_debit.aggregate(t=Sum('montant'))['t'] or Decimal('0')
        credits = self.ecritures_as_credit.aggregate(t=Sum('montant'))['t'] or Decimal('0')
        if self.nature in [self.Nature.ACTIF, self.Nature.CHARGE]:
            return debits - credits
        return credits - debits


class Journal(models.Model):
    code = models.CharField(max_length=10, unique=True)
    nom = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Journal'
        verbose_name_plural = 'Journaux'
        ordering = ['code']

    def __str__(self):
        return f"{self.code} - {self.nom}"


class EcritureComptable(models.Model):
    journal = models.ForeignKey(Journal, on_delete=models.PROTECT, related_name='ecritures')
    numero_piece = models.CharField(max_length=50)
    date_ecriture = models.DateField()
    date_piece = models.DateField()
    libelle = models.CharField(max_length=500)
    cree_par = models.ForeignKey('users.User', on_delete=models.PROTECT, related_name='ecritures_comptables')
    valide_par = models.ForeignKey('users.User', null=True, blank=True, on_delete=models.SET_NULL, related_name='ecritures_validees')
    is_active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Ecriture Comptable'
        verbose_name_plural = 'Ecritures Comptables'
        ordering = ['-date_ecriture', '-id']

    def __str__(self):
        return f"{self.numero_piece} - {self.libelle}"

    @property
    def total_debit(self):
        return sum(l.montant for l in self.lignes.filter(type_ligne='debit'))
    
    @property
    def total_credit(self):
        return sum(l.montant for l in self.lignes.filter(type_ligne='credit'))
    
    @property
    def is_balancee(self):
        return self.total_debit == self.total_credit


class LigneEcriture(models.Model):
    class TypeLigne(models.TextChoices):
        DEBIT = 'debit', 'Debit'
        CREDIT = 'credit', 'Credit'

    ecriture = models.ForeignKey(EcritureComptable, on_delete=models.CASCADE, related_name='lignes')
    compte = models.ForeignKey(CompteComptable, on_delete=models.PROTECT, related_name='ecritures')
    type_ligne = models.CharField(max_length=10, choices=TypeLigne.choices)
    montant = models.DecimalField(max_digits=14, decimal_places=2)
    reference = models.CharField(max_length=100, blank=True)
    observation = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Ligne Ecriture'
        verbose_name_plural = 'Lignes Ecriture'
        ordering = ['id']

    def __str__(self):
        return f"{self.compte.numero} - {self.montant}"
