from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from tasks.models import Tache, SousTache
import json


class AjaxTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@gmail.com',
            password='test123'
        )

        self.tache = Tache.objects.create(
            utilisateur=self.user,
            titre='Tes Tache',
        )

        self.sous_tache = SousTache.objects.create(
            tache_principale=self.tache,
            titre='Tes Sous Tache',
        )

        self.client.login(username='testuser', password='test123')

    def test_toggle_sous_tache(self):
        """test du toggle sous tache"""
        initial_state = self.sous_tache.complete

        response = self.client.post(
            reverse('toggle_sous_tache', args=[self.sous_tache.pk]),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )

        self.assertEqual(response.status_code, 200)
        self.sous_tache.refresh_from_db()
        self.assertEqual(self.sous_tache.complete, not initial_state)

        data = response.json()
        self.assertIn('complete', data)
        self.assertEqual(data['complete'], self.sous_tache.complete)


    def test_update_statut_tache(self):
        """test de la mise à jour du statut via ajax"""
        response = self.client.post(
            reverse('update_statut_tache', args=[self.sous_tache.pk]),
            {'statut': 'termine'},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )

        self.assertEqual(response.status_code, 200)
        self.tache.refresh_from_db()
        self.assertEqual(self.tache.statut, 'termine')

        data = response.json()
        self.assertTrue(data['success'])
        self.assertEqual(data['statut'], 'termine')


    def test_update_statut_tache_invalide(self):
        """test de la mise ç our avec un statut invalide"""
        response = self.client.post(
            reverse('update_statut_tache', args=[self.sous_tache.pk]),
            {'statut': 'satut_invalide'},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )

        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertFalse(data['success'])