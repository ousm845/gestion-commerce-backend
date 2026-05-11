# Instructions to Fix the Database Error

## The Problem
The error `no such column: finance_caisse.solde_especes` occurs because the database table `finance_caisse` is missing some columns that are defined in the model.

## Solution: Run the Migration

You need to apply the migration on your local machine. Please run this command in your terminal:

```
bash
cd c:\Users\Mouhamed saliou\Desktop\gestion-commerce\backend
python manage.py migrate finance
```

If that doesn't work, try:

```
bash
cd c:\Users\Mouhamed saliou\Desktop\gestion-commerce\backend
python manage.py migrate
```

## Alternative: Run the Python Script

If the Django migration doesn't work, you can run the Python script I created:

```
bash
cd c:\Users\Mouhamed saliou\Desktop\gestion-commerce\backend
python apply_migration.py
```

## Alternative: Run SQL Directly

If neither of the above works, you can run the SQL directly in SQLite:

```
bash
cd c:\Users\Mouhamed saliou\Desktop\gestion-commerce\backend
sqlite3 db.sqlite3
```

Then in the SQLite prompt, run:
```
sql
ALTER TABLE finance_caisse ADD COLUMN solde_especes REAL DEFAULT 0;
ALTER TABLE finance_caisse ADD COLUMN solde_orange_money REAL DEFAULT 0;
ALTER TABLE finance_caisse ADD COLUMN solde_wave REAL DEFAULT 0;
ALTER TABLE finance_caisse ADD COLUMN solde_carte REAL DEFAULT 0;
ALTER TABLE finance_caisse ADD COLUMN solde_ouverture REAL DEFAULT 0;
ALTER TABLE finance_caisse ADD COLUMN solde_fermeture REAL DEFAULT 0;
.quit
```

## After Applying the Fix

After applying any of these solutions, restart your Django development server:
```
bash
python manage.py runserver
```

The error should be resolved and `/api/stocks/` should work correctly.
