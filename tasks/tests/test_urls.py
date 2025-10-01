from django.test import TestCase
from django.urls import reverse, resolve
from tasks import views

class URLTests(TestCase):
    def test_accueil_url(self):
        """Test de l'url d'ccueil"""
        url = reverse('accueil')
        self.assertEqual(resolve(url).func, views.accueil)

    def test_inscription_url(self):
        """Test de l'url d'inscription"""
        url = reverse('inscription')
        self.assertEqual(url, '/inscription/')
        self.assertEqual(resolve(url).func, views.inscription)

    def test_tableau_de_bord_url(self):
        """Test de l'url tableu de bord"""
        url = reverse('tableau_de_bord')
        self.assertEqual(url, '/tableau-de-bord/')
        self.assertEqual(resolve(url).func, views.tableau_de_bord)

    def test_liste_taches_url(self):
        """test de l'url liste des tâches"""
        url = reverse('liste_taches')
        self.assertEqual(url, '/taches/')
        self.assertEqual(resolve(url).func, views.liste_taches)

    def test_creer_taches_url(self):
        """test de l'url de création de tache"""
        url = reverse('creer_tache')
        self.assertEqual(url, '/taches/creer/')
        self.assertEqual(resolve(url).func, views.creer_tache)

    def test_detail_tache_url(self):
        """test de l'url détail tâche"""
        url = reverse('detail_tache', kwargs={'pk': 1})
        self.assertEqual(url, '/taches/1/')
        self.assertEqual(resolve(url).func, views.detail_tache)