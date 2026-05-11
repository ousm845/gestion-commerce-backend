#!/usr/bin/env python
"""Script to create test users"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(__file__))
django.setup()

from apps.users.models import User

# Create test users if they don't exist
test_users = [
    {'username': 'jean', 'first_name': 'Jean', 'last_name': 'Dupont', 'email': 'jean.dupont@example.com', 'role': 'admin'},
    {'username': 'marie', 'first_name': 'Marie', 'last_name': 'Martin', 'email': 'marie.martin@example.com', 'role': 'gestionnaire'},
    {'username': 'paul', 'first_name': 'Paul', 'last_name': 'Bernard', 'email': 'paul.bernard@example.com', 'role': 'caissier'},
    {'username': 'anne', 'first_name': 'Anne', 'last_name': 'Durand', 'email': 'anne.durand@example.com', 'role': 'superviseur'},
    {'username': 'kouassi', 'first_name': 'Kouassi', 'last_name': 'Amani', 'email': 'kouassi.amani@example.com', 'role': 'chauffeur'},
]

created = 0
for user_data in test_users:
    username = user_data['username']
    if not User.objects.filter(username=username).exists():
        user = User.objects.create_user(
            username=username,
            email=user_data['email'],
            password='password123',
            first_name=user_data['first_name'],
            last_name=user_data['last_name'],
            role=user_data['role']
        )
        print(f"Created user: {username}")
        created += 1
    else:
        print(f"User already exists: {username}")

print(f"\nTotal users created: {created}")
print(f"Total users in database: {User.objects.count()}")

