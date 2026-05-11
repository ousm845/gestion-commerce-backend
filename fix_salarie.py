import sqlite3
import os

# Chemin vers la base de données
db_path = os.path.join(os.path.dirname(__file__), 'db.sqlite3')

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("Vérification de la table actuelle...")
cursor.execute("PRAGMA table_info(finance_salarie)")
columns = cursor.fetchall()
print("Colonnes actuelles:", columns)

print("\nSuppression de la contrainte NOT NULL sur type_contrat_id...")

# Pour SQLite, on doit recréer la table
# 1. Créer une table temporaire
cursor.execute('''
CREATE TABLE finance_salarie_temp (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL UNIQUE,
    type_contrat_id INTEGER,
    date_embauche DATE NOT NULL,
    salaire_base REAL NOT NULL,
    avantages TEXT,
    numero_cnps VARCHAR(50),
    numero_carte_identite VARCHAR(50),
    banque VARCHAR(100),
    numero_compte VARCHAR(50),
    statut VARCHAR(20) NOT NULL,
    date_creation DATETIME NOT NULL,
    date_modification DATETIME NOT NULL
)
''')

# 2. Copier les données
cursor.execute('INSERT INTO finance_salarie_temp SELECT * FROM finance_salarie')

# 3. Supprimer l'ancienne table
cursor.execute('DROP TABLE finance_salarie')

# 4. Renommer la nouvelle table
cursor.execute('ALTER TABLE finance_salarie_temp RENAME TO finance_salarie')

conn.commit()

print("\nVérification après modification...")
cursor.execute("PRAGMA table_info(finance_salarie)")
columns = cursor.fetchall()
print("Colonnes après modification:", columns)

conn.close()
print("\n✅ Migration réussie! Le champ type_contrat_id accepte maintenant NULL.")
