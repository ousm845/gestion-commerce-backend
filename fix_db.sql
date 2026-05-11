-- Script SQL pour supprimer la contrainte NOT NULL sur type_contrat_id

-- Créer une nouvelle table sans la contrainte NOT NULL
CREATE TABLE IF NOT EXISTS finance_salarie_new (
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
);

-- Copier les données existantes
INSERT INTO finance_salarie_new 
SELECT id, user_id, type_contrat_id, date_embauche, salaire_base, avantages, 
       numero_cnps, numero_carte_identite, banque, numero_compte, statut, 
       date_creation, date_modification 
FROM finance_salarie;

-- Supprimer l'ancienne table
DROP TABLE finance_salarie;

-- Renommer la nouvelle table
ALTER TABLE finance_salarie_new RENAME TO finance_salarie;
