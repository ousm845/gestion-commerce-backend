#!/usr/bin/env python
"""
Script to add missing columns to finance_caisse table.
Run this from the backend directory: python apply_migration.py
"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.db import connection

def add_missing_columns():
    """Add missing columns to finance_caisse table"""
    
    columns_to_add = [
        ('solde_especes', 'REAL DEFAULT 0'),
        ('solde_orange_money', 'REAL DEFAULT 0'),
        ('solde_wave', 'REAL DEFAULT 0'),
        ('solde_carte', 'REAL DEFAULT 0'),
        ('solde_ouverture', 'REAL DEFAULT 0'),
        ('solde_fermeture', 'REAL DEFAULT 0'),
    ]
    
    with connection.cursor() as cursor:
        # Check current columns
        cursor.execute("PRAGMA table_info(finance_caisse)")
        existing_columns = {row[1] for row in cursor.fetchall()}
        print(f"Existing columns: {existing_columns}")
        
        # Add missing columns
        for col_name, col_def in columns_to_add:
            if col_name not in existing_columns:
                try:
                    sql = f"ALTER TABLE finance_caisse ADD COLUMN {col_name} {col_def}"
                    cursor.execute(sql)
                    print(f"✓ Added column: {col_name}")
                except Exception as e:
                    print(f"✗ Error adding {col_name}: {e}")
            else:
                print(f"- Column already exists: {col_name}")
        
        # Verify columns after adding
        cursor.execute("PRAGMA table_info(finance_caisse)")
        new_columns = {row[1] for row in cursor.fetchall()}
        print(f"\nColumns after migration: {new_columns}")

if __name__ == '__main__':
    print("Starting migration...")
    add_missing_columns()
    print("\nMigration complete!")
