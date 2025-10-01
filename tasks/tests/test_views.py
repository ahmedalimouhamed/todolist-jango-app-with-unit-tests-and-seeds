from datetime import timedelta

from django.http import response
from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.utils import timezone

from tasks.models import Categorie, Tache, SousTache
from django.urls import reverse

class ViewsTestCase(TestCase):
    def setUp(self):
        """Configuration initiale pour les tests de vues"""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='test123'
        )

        self.categorie = Categorie.objects.create(
            nom='Test Catégorie',
            utilisateur = self.user
        )

        self.tache = Tache.objects.create(
            utilisateur = self.user,
            titre = 'Test Tache',
            description = 'Description Tache',
            categorie = self.categorie,
        )

        self.sous_tache = SousTache.objects.create(
            tache_principale = self.tache,
            titre = 'Sous-tache Test'
        )

    def test_accueil_redirige_vrs_tableau_de_bord_si_connecte(self):
        """test que la page d'accueil redirige vers le tableau de bord si connecté"""
        self.client.login(username='testuser', password='test123')
        response = self.client.get(reverse('accueil'))
        self.assertRedirects(response, reverse('tableau_de_bord'))

    def test_accueil_affiche_page_si_deconnecte(self):
        """Test que la page d'accueil s'affiche se déconnecté"""
        response = self.client.get(reverse('accueil'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tasks/accueil.html')
        self.assertContains(response, 'Bienvenue sur TodoList')

    def test_inscription(self):
        """test de la page d'inscription"""
        response = self.client.get(reverse('inscription'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tasks/inscription.html')

    def test_inscription_creation_utilisateur(self):
        """test de création d'utilisateur via inscription"""
        data = {
            'username': 'newuser',
            'email': 'new@example.com',
            'password1': 'complexPassword123',
            'password2': 'complexPassword123',
        }

        response = self.client.post(reverse('inscription'), data)
        self.assertTrue(User.objects.filter(username='newuser').exists())
        self.assertRedirects(response, reverse('tableau_de_bord'))


    def test_tableau_de_bord_requiert_connexion(self):
        """test que le tableau de bord cécessite une connexion"""
        response = self.client.get(reverse('tableau_de_bord'))
        self.assertRedirects(response, f"{reverse('connexion')}?next={reverse('tableau_de_bord')}")

    def test_tableau_de_bord_connecte(self):
        """test du tableau de bord pour un utilisateur connecté"""
        self.client.login(username='testuser', password='test123')
        response = self.client.get(reverse('tableau_de_bord'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tasks/tableau_de_bord.html')
        self.assertContains(response, 'Tableau de Bord')
        self.assertIn('taches_total', response.context)

    def test_liste_taches_connecte(self):
        """Test de la liste des taches pour un utilisateur connecté"""
        self.client.login(username='testuser', password='test123')
        response = self.client.get(reverse('liste_taches'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tasks/liste_taches.html')
        self.assertIn('taches', response.context)
        self.assertContains(response, 'Test Tache')


    def test_liste_taches_filtrage(self):
        """test du filtrage des taches"""
        self.client.login(username='testuser', password='test123')

        Tache.objects.create(
            utilisateur = self.user,
            titre = 'Tache Terminée',
            statut = 'termine'
        )

        response = self.client.get(f'{reverse("liste_taches")}?statut=termine')
        taches = response.context['taches']
        self.assertEqual(len(taches), 1)
        self.assertEqual(taches.first().titre, 'Tache Terminée')


    def test_creer_tache(self):
        """test création d'une tache"""
        self.client.login(username='testuser', password='test123')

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

        response = self.client.post(reverse('creer_tache'), data, follow=True)

        self.assertTrue(Tache.objects.filter(titre='Nouvelle Tache').exists())
        nouvelle_tache = Tache.objects.get(titre='Nouvelle Tache')
        self.assertRedirects(response, reverse('detail_tache', args=[nouvelle_tache.pk]))


    def test_detail_tache(self):
        """Test de la page détai d'une tâche"""
        self.client.login(username='testuser', password='test123')
        response = self.client.get(reverse('detail_tache', kwargs={'pk': self.tache.pk}))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tasks/detail_tache.html')
        self.assertEqual(response.context['tache'], self.tache)
        self.assertContains(response, 'Test Tache')

    def test_detail_tache_autre_utilisateur(self):
        """Test q'un utilisateur ne pur pas voir les tâche d'un autre"""
        self.user = User.objects.create_user(
            username='otheruser',
            password='test123'
        )
        self.client.login(username='otheruser', password='test123')
        response = self.client.get(reverse('detail_tache', args=[self.tache.pk]))
        self.assertEqual(response.status_code, 404)

    def test_supprimer_tache(self):
        """Test de suppression d'une tâche"""
        self.client.login(username='testuser', password='test123')

        # première récupération de la page de confirmation
        url = reverse('supprimer_tache', args=[self.tache.pk])
        response = self.client.get(url)  # GET pour afficher le formulaire de confirmation
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tasks/supprimer_tache.html')

        # POST pour supprimer la tâche
        response = self.client.post(url)
        self.assertFalse(Tache.objects.filter(pk=self.tache.pk).exists())
        self.assertRedirects(response, reverse('liste_taches'))

    def test_gerer_categories(self):
        """Test de la page de gestion des catégories"""
        self.client.login(username='testuser', password='test123')
        response = self.client.get(reverse('gerer_categories'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tasks/gerer_categories.html')
        self.assertIn('categories', response.context)


    def test_creation_categorie(self):
        """test de création d'une catégorie"""
        self.client.login(username='testuser', password='test123')

        data = {
            'nom' : 'nouvelle catégorie',
            'couleur': "#000000"
        }

        response = self.client.post(reverse('gerer_categories'), data)
        self.assertTrue(Categorie.objects.filter(nom='nouvelle catégorie').exists())
        self.assertRedirects(response, reverse('gerer_categories'))


    def test_ajout_sous_tache(self):
        """test d'jout d'une sous tache"""
        self.client.login(username='testuser', password='test123')

        data={
            'titre': 'Nouvelle Sous-tache',
            'form_type': 'sous_tache',
        }

        response = self.client.post(
            reverse('detail_tache', args=[self.tache.pk]),
            data,
            follow=True  # pour récupérer le contexte si form invalide
        )

        # debug si form invalide
        if response.context and 'form_sous_tache' in response.context:
            print(response.context['form_sous_tache'].errors)

        self.assertTrue(SousTache.objects.filter(titre='Nouvelle Sous-tache').exists())
        self.assertRedirects(response, reverse('detail_tache', args=[self.tache.pk]))
