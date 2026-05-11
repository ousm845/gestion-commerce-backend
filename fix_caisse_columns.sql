-- This SQL script adds the missing columns to the finance_caisse table
-- Run this in your SQLite database if Django migration fails

ALTER TABLE finance_caisse ADD COLUMN solde_especes decimal(14,2) DEFAULT 0;
ALTER TABLE finance_caisse ADD COLUMN solde_orange_money decimal(14,2) DEFAULT 0;
ALTER TABLE finance_caisse ADD COLUMN solde_wave decimal(14,2) DEFAULT 0;
ALTER TABLE finance_caisse ADD COLUMN solde_carte decimal(14,2) DEFAULT 0;
ALTER TABLE finance_caisse ADD COLUMN solde_ouverture decimal(14,2) DEFAULT 0;
ALTER TABLE finance_caisse ADD COLUMN solde_fermeture decimal(14,2) DEFAULT 0;
