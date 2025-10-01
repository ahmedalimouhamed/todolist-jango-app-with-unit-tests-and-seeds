from datetime import timedelta

from django.test import TestCase
from django.contrib.auth.models import User
from django.utils import timezone

from tasks.forms import (
    FormulaireInscription, FormulaireTache, FormulaireCategorie, FormulaireSousTache, FormulaireFiltreTache
)
from tasks.models import Categorie

class FormTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='test123'
        )

        self.categorie = Categorie.objects.create(
            nom = 'Test Catégorie',
            utilisateur = self.user,
        )

    def test_formulaire_inscription(self):
        """test du formulaire d'inscription"""
        data = {
            "username": "newuser",
            "email": "new@email.com",
            "password1": "complextPassword123",
            "password2": "complextPassword123",
        }

        form = FormulaireInscription(data=data)
        self.assertTrue(form.is_valid())

    def test_formulaire_inscription_mot_de_passe_differents(self):
        """test du formulaire d'insription avec mots de passe différentes"""
        data = {
            "username": "newuser",
            "email": "new@email.com",
            "password1": "complextPassword123",
            "password2": "complextPassword321",
        }

        form = FormulaireInscription(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn("password2", form.errors)

    def test_formulaire_tache_valide(self):
        """Test du formulaire de tache avec données valides"""
        cat = Categorie.objects.create(utilisateur=self.user, nom="Test", couleur="#fff")
        date_echeance = (timezone.now() + timedelta(days=1)).strftime('%Y-%m-%dT%H:%M')

        data = {
            'titre': 'Nouvelle Tache',
            'description': 'Description Nouvelle Tache',
            'priorite': 'moyenne',
            'statut': 'a_faire',
            'categorie': cat.pk,
            'date_echeance': date_echeance,
            'progression': 0
        }
        form = FormulaireTache(data=data, utilisateur=self.user)
        self.assertTrue(form.is_valid())

    def test_formulaire_tache_titre_obligatoire(self):
        """Test du formulaire de tache avec données valides"""
        cat = Categorie.objects.create(utilisateur=self.user, nom="Test", couleur="#fff")
        date_echeance = (timezone.now() + timedelta(days=1)).strftime('%Y-%m-%dT%H:%M')

        data = {
            'description': 'Description Nouvelle Tache',
            'priorite': 'moyenne',
            'statut': 'a_faire',
            'categorie': cat.pk,
            'date_echeance': date_echeance,
            'progression': 0
        }
        form = FormulaireTache(data=data, utilisateur=self.user)
        self.assertFalse(form.is_valid())
        self.assertIn("titre", form.errors)


    def test_formulaire_categorie_valide(self):
        """test du formulaire de categorie avec données valides"""
        data = {
            'nom': 'Nouvelle catégorie',
            'couleur': '#ff0000',
        }

        form = FormulaireCategorie(data=data)
        self.assertTrue(form.is_valid())

    def test_formulaire_sous_tache_valide(self):
        """test du formulaire de sous tache avec données valides"""

        data = {
            'titre' : 'Nouvelle sous tache'
        }

        form = FormulaireSousTache(data=data)
        self.assertTrue(form.is_valid())

    def test_formulaire_filtre_taches(self):
        """Test du formulaire de filtrage es taches"""
        data = {
            'statut' : 'a_faire',
            'priorite' : 'haute',
            'important': True
        }

        form = FormulaireFiltreTache(data=data, utilisateur=self.user)
        self.assertTrue(form.is_valid())


