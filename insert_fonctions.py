import sqlite3
import os

# Connect to the database
db_path = os.path.join(os.path.dirname(__file__), 'db.sqlite3')
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Check if table exists
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='personnel_fonction'")
table_exists = cursor.fetchone()

if table_exists:
    print("Table personnel_fonction exists")
    
    # Check if there are any records
    cursor.execute("SELECT COUNT(*) FROM personnel_fonction")
    count = cursor.fetchone()[0]
    print(f"Current count: {count}")
    
    if count == 0:
        # Insert functions
        fonctions = [
            ('Vendeur', 'Responsable des ventes', 50000, 1),
            ('Caissier', 'Gestionnaire de caisse', 55000, 1),
            ('Gestionnaire de stock', 'Gestion des produits', 60000, 1),
            ('Superviseur', 'Supervision generale', 80000, 1),
            ('Chauffeur', 'Livraison et transport', 45000, 1),
            ('Maintenancier', 'Maintenance et reparations', 50000, 1),
            ('Agent de nettoyage', 'Hygiene et propret', 40000, 1),
            ('Secretaire', 'Accueil et administration', 55000, 1),
        ]
        
        cursor.executemany(
            "INSERT INTO personnel_fonction (nom, description, salaire_base, est_active) VALUES (?, ?, ?, ?)",
            fonctions
        )
        conn.commit()
        print(f"Inserted {len(fonctions)} functions")
    else:
        print("Functions already exist")
        
    # Show all functions
    cursor.execute("SELECT id, nom FROM personnel_fonction")
    for row in cursor.fetchall():
        print(f"  ID: {row[0]}, Nom: {row[1]}")
else:
    print("Table personnel_fonction does NOT exist!")

conn.close()

