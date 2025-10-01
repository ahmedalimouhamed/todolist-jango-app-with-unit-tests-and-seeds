from django.test import TestCase
from django.contrib.auth.models import User
from tasks.models import Categorie, Tache, SousTache
from django.utils import timezone
from datetime import timedelta

class ModelTests(TestCase):
    def setUp(self):
        """Configuration initiale pour tous les tests"""
        self.user = User.objects.create_user(
            username="testuser",
            email="test@test.com",
            password="test123"
        )

        self.categorie = Categorie.objects.create(
            nom = 'Travail',
            couleur = '#dc3545',
            utilisateur = self.user
        )

    def test_creation_categorie(self):
        """Test de creation d'une catégorie"""
        self.assertEqual(self.categorie.nom, 'Travail')
        self.assertEqual(self.categorie.couleur, '#dc3545')
        self.assertEqual(self.categorie.utilisateur, self.user)
        self.assertEqual(str(self.categorie), 'Travail')

    def test_creation_tache(self):
        """Test de création d'une tâche"""
        tache = Tache.objects.create(
            utilisateur = self.user,
            titre = 'Test Tache',
            description = 'Test description',
            categorie=self.categorie,
            priorite='haute',
            statut='a_faire',
            date_echeance=timezone.now() + timedelta(days=7),
            est_important=True,
            progression=50
        )

        self.assertEqual(tache.titre, 'Test Tache')
        self.assertEqual(tache.utilisateur, self.user)
        self.assertEqual(tache.categorie, self.categorie)
        self.assertEqual(tache.priorite, 'haute')
        self.assertEqual(tache.statut, 'a_faire')
        self.assertEqual(tache.est_important, True)
        self.assertEqual(tache.progression, 50)
        self.assertTrue(tache.date_creation)
        self.assertEqual(str(tache), 'Test Tache')


    def test_tache_est_en_retard(self):
        """Test de la méthode est_en_retard"""
        #tache en retard
        tache_retard = Tache.objects.create(
            utilisateur = self.user,
            titre = 'Tache en retard',
            date_echeance = timezone.now() - timedelta(days=1),
            statut = 'a_faire'
        )

        self.assertTrue(tache_retard.est_en_retard())

        tache_ok = Tache.objects.create(
            utilisateur = self.user,
            titre = 'Tache ok',
            date_echeance = timezone.now() + timedelta(days=1),
            statut = 'a_faire'
        )

        self.assertFalse(tache_ok.est_en_retard())

        tache_terminee = Tache.objects.create(
            utilisateur = self.user,
            titre = 'Tache terminée',
            date_echeance = timezone.now() + timedelta(days=1),
            statut = 'termine'
        )
        self.assertFalse(tache_terminee.est_en_retard())


    def test_tache_jours_restants(self):
        """Test de la methode jours_restants"""
        tache = Tache.objects.create(
            utilisateur = self.user,
            titre = 'Test Jours restants',
            date_echeance = timezone.now() + timedelta(days=5),
        )

        self.assertEqual(tache.jours_restants(), 4)

        tache_sans_echeance = Tache.objects.create(
            utilisateur = self.user,
            titre = 'Tache sans echeance',
        )

        self.assertIsNone(tache_sans_echeance.jours_restants())


    def test_tache_get_absolute_url(self):
        """Test de la methode get_bsolute_url"""
        tache = Tache.objects.create(
            utilisateur = self.user,
            titre = 'Test URL'
        )

        expected_url = f'/taches/{tache.pk}/'
        self.assertEqual(tache.get_absolute_url(), expected_url)


    def test_sauvgarger_tache_termine(self):
        """Test de la sauvgarde automatique quan un tâche est terminé"""
        tache = Tache.objects.create(
            utilisateur = self.user,
            titre = 'Test Sauvgarde',
            statut = 'a_faire',
            progression = 50
        )

        tache.statut = 'termine'
        tache.sauvgarder()

        tache.refresh_from_db()
        self.assertEqual(tache.statut, 'termine')
        self.assertEqual(tache.progression, 100)
        self.assertIsNotNone(tache.date_accomplissement)

    def tet_creation_sous_tache(self):
        """test de la methode creation_sous_tache"""
        tache = Tache.objects.create(
            utilisateur = self.user,
            titre = 'Tache Principale'
        )

        sous_tache = SousTache.objects.create(
            tache_principale=tache,
            titre = 'Sous-tache Test',
            ordre = 1
        )

        self.assertEqual(sous_tache.titre, 'Sous-tache test')
        self.assertEqual(sous_tache.ordre, 1)
        self.assertFalse(sous_tache.complete)
        self.assertEqual(str(sous_tache), 'Sous-tache Test')

    def test_ordering_taches(self):
        """test de l'orde par défaut des tâches"""
        tache1 = Tache.objects.create(
            utilisateur = self.user,
            titre = 'Tache 1'
        )

        tache2 = Tache.objects.create(
            utilisateur=self.user,
            titre='Tache 2'
        )

        taches = Tache.objects.all()
        self.assertEqual(len(taches), 2)
        self.assertEqual(taches[0], tache2)
        self.assertEqual(taches[1], tache1)

    def test_ordering_sous_tache(self):
        """test de l'ordre des sous taches"""
        tache = Tache.objects.create(
            utilisateur=self.user,
            titre = 'Tache Principale'
        )

        sous_tache1 = SousTache.objects.create(
            tache_principale=tache,
            titre = 'Sous-tache 1',
            ordre = 2
        )

        sous_tache2 = SousTache.objects.create(
            tache_principale=tache,
            titre='Sous-tache 2',
            ordre=1
        )

        sous_taches = SousTache.objects.all()
        self.assertEqual(len(sous_taches), 2)
        self.assertEqual(sous_taches[0], sous_tache2)
        self.assertEqual(sous_taches[1], sous_tache1)
