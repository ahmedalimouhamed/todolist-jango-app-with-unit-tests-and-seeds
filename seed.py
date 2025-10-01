import os
import django
from django.utils import timezone
from datetime import datetime, timedelta
import random

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'todolist.settings')
django.setup()

from django.contrib.auth.models import User
from tasks.models import Categorie, Tache, SousTache

def clear_data():
    """Nettoyer les données existantes"""
    print("Nettoyage des données existantes...")
    SousTache.objects.all().delete()
    Categorie.objects.all().delete()
    User.objects.filter(is_superuser=False).delete()


def create_users():
    """créer des utilisateurs"""
    print("Création des utilisateurs...")

    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser(
            username = "admin",
            email = "admin@admin.com",
            password = "admin123"
        )
        print("superuser créé : admin / admin123")

    users_data = [
        {'username': 'marie', 'email': 'marie@gmail.com', 'password': 'test123'},
        {'username': 'pierre', 'email': 'pierre@gmail.com', 'password': 'test123'},
        {'username': 'ahmed', 'email': 'ahmed@gmail.com', 'password': 'test123'},
    ]

    users = []

    for user_data in users_data:
        user, created = User.objects.get_or_create(
            username = user_data['username'],
            defaults = {
                'email' : user_data['email'],
                'password' : user_data['password'],
            }
        )

        if created:
            user.set_password(user_data['password'])
            user.save()
            print(f"Utilisateur créé: {user.username} / {user_data['password']}")

        users.append(user)

    return users


def create_categories(users):
    """créer des catégories pour chaque utilisateur"""
    print("Création des catégories...")

    categories_data = [
        {'nom': 'Travail', 'couleur': '#dc3545'},
        {'nom': 'Personnel', 'couleur': '#0d6efd'},
        {'nom': 'Etudes', 'couleur': '#198754'},
        {'nom': 'Santé', 'couleur': '#6f42c4'},
        {'nom': 'Projets', 'couleur': '#fd7e14'},
        {'nom': 'Courses', 'couleur': '#206997'},
        {'nom': 'Sport', 'couleur': '#e83e8c'},
    ]

    all_categories = []
    for user in users:
        for cat_data in categories_data:
            categorie, created = Categorie.objects.get_or_create(
                nom = cat_data['nom'],
                utilisateur = user,
                defaults = {'couleur' : cat_data['couleur']},
            )

            if created:
                all_categories.append(categorie)

    print(f"{len(all_categories)} categories créées")
    return all_categories


def create_taches(users, categories):
    """créer tâches de test"""
    print("Création des taches...")

    verbes = ['Finaliser', 'Préparer', 'Réviser', 'Organiser', 'Planifier', 'Créer', 'Analyser', 'Développer']
    sujets = ['rapport', 'présentation', 'budget', 'réunion', 'prjet', 'documentation', 'code', 'design']
    complements = ['trimistriel', 'client', 'équipe', 'site web', 'application', 'démo', 'tests']

    taches = []

    for user in users:
        user_categories = [cat for cat in categories if cat.utilisateur == user]

        for i in range(random.randint(15, 20)):
            titre = f"{random.choice(verbes)} {random.choice(sujets)} {random.choice(complements)}"

            if i % 5 == 0:
                titre = f"{titre} #{i + 1}"

            date_creation = timezone.now() - timedelta(days = random.randint(0, 30))
            date_echeance = None
            date_accomplissement = None

            if random.random() > 0.3:
                date_echeance = date_creation + timedelta(days = random.randint(1, 15))

            statut_weights = [0.3, 0.3, 0.3, 0.1]

            statut = random.choices(
                ['a_faire', 'en_cours', 'termine', 'reporte'],
                weights = statut_weights
            )[0]

            if statut == 'termine' and date_echeance:
                date_accomplissement = date_echeance - timedelta(days = random.randint(0, 2))

            priorite_weights = [0.2, 0.5, 0.2, 0.1]
            priorite = random.choices(
                ['faible', 'moyenne', 'haute', 'urgente'],
                weights = priorite_weights
            )[0]

            tache = Tache.objects.create(
                utilisateur=user,
                titre=titre,
                description=f"Description détaillée pour la tâche '{titre}'. Cette tâche nécessite une attention particulière et doit être réalisée avec soin.",
                categorie=random.choice(user_categories) if user_categories and random.random() > 0.2 else None,
                priorite=priorite,
                statut=statut,
                date_creation=date_creation,
                date_echeance=date_echeance,
                date_accomplissement=date_accomplissement,
                est_important=random.random() > 0.7,  # 30% des tâches sont importantes
                progression=random.randint(0, 100) if statut != 'termine' else 100
            )
            taches.append(tache)

    print(f"{len(taches)} tâches créées")
    return taches


def create_sous_taches(taches):
    """Créer sous tâches pour certaines tâches"""
    print("création de sous tâches...")

    sous_taches_data = [
        "Recherche d'information",
        "Premier jet",
        "Révision",
        "Validation",
        "Finalisation",
        "Présentation",
        "Documenation",
        "Tests",
        "Déploiement",
        "Feedback"
    ]

    sous_taches_crees = 0

    for tache in taches:
        if random.random() > 0.6:
            nb_sous_taches = random.randint(2, 5)
            sous_taches_slection = random.sample(sous_taches_data, min(nb_sous_taches, len(sous_taches_data)))

            for i, titre_sous_taches in enumerate(sous_taches_slection):
                complete = random.random() > 0.5
                SousTache.objects.create(
                    tache_principale = tache,
                    titre = titre_sous_taches,
                    complete = complete,
                    ordre = i
                )
                sous_taches_crees += 1

    print(f"{sous_taches_crees} sous-tâches créées")


def create_example_tasks_for_demo(users, categories):
    """créer des tâches d'exemple spécifiques pour la démo"""
    print("création des tâches de démonstration...")

    demo_tasks = [
        {
            'titre': 'Finaliser le rapport trimestriel',
            'description': 'Compiler les données des ventes et préparer la présentation pour la réunion du comité.',
            'priorite': 'haute',
            'statut': 'en_cours',
            'est_important': True,
            'progression': 75,
            'jours_echeance': 2
        },
        {
            'titre': 'Préparer la réunion d\'équipe',
            'description': 'Créer l\'ordre du jour et envoyer les invitations aux participants.',
            'priorite': 'moyenne',
            'statut': 'a_faire',
            'est_important': False,
            'progression': 30,
            'jours_echeance': 5
        },
        {
            'titre': 'Réviser le code du module utilisateur',
            'description': 'Vérifier les performances et corriger les bugs identifiés.',
            'priorite': 'moyenne',
            'statut': 'a_faire',
            'est_important': True,
            'progression': 0,
            'jours_echeance': 7
        },
        {
            'titre': 'Faire les courses de la semaine',
            'description': 'Acheter les produits alimentaires et les fournitures ménagères.',
            'priorite': 'faible',
            'statut': 'a_faire',
            'est_important': False,
            'progression': 0,
            'jours_echeance': 1
        },
        {
            'titre': 'Planifier les vacances d\'été',
            'description': 'Réserver les billets d\'avion et l\'hébergement.',
            'priorite': 'moyenne',
            'statut': 'en_cours',
            'est_important': False,
            'progression': 40,
            'jours_echeance': 30
        },
        {
            'titre': 'Terminer la formation Django',
            'description': 'Compléter les derniers modules et faire le projet final.',
            'priorite': 'haute',
            'statut': 'termine',
            'est_important': True,
            'progression': 100,
            'jours_echeance': -5  # Déjà passé
        },
        {
            'titre': 'Préparer la présentation client',
            'description': 'Créer les slides et répéter le pitch.',
            'priorite': 'urgente',
            'statut': 'en_cours',
            'est_important': True,
            'progression': 60,
            'jours_echeance': 1
        },
        {
            'titre': 'Nettoyer le garage',
            'description': 'Trier les objets et organiser l\'espace de stockage.',
            'priorite': 'faible',
            'statut': 'reporte',
            'est_important': False,
            'progression': 10,
            'jours_echeance': 10
        },
    ]

    for user in users[:1]:
        user_categories = [cat for cat in categories if cat.utilisateur == user]

        for task_data in demo_tasks:
            date_echeance = timezone.now() + timedelta(days=task_data['jours_echeance'])
            date_accomplissement = None
            if task_data['statut'] == 'termine':
                date_accomplissement = date_echeance - timedelta(days = 1)

            tache = Tache.objects.create(
                utilisateur = user,
                titre = task_data['titre'],
                description = task_data['description'],
                categorie = random.choice(categories) if user_categories else None,
                priorite = task_data['priorite'],
                statut = task_data['statut'],
                date_creation = timezone.now() - timedelta(days = random.randint(1, 10)),
                date_echeance = date_echeance,
                date_accomplissement = date_accomplissement,
                est_important = task_data['est_important'],
                progression = task_data['progression']
            )

            if task_data['titre'] in ['Finaliser le rapport trimestriel', 'Préparer la présentation client']:
                sous_taches_exemple = [
                    "Collecter les données",
                    "Analyser les résultats",
                    "Créer les graphiques",
                    "Rédiger le résumé",
                    "Relire et corriger"
                ]

                for i, sous_titre in enumerate(sous_taches_exemple):
                    complete = i < 3
                    SousTache.objects.create(
                        tache_principale = tache,
                        titre = sous_titre,
                        complete=complete,
                        ordre=i
                    )


def run_seed():
    """Exécuter le peuplement de la base"""
    print("début de peuplement de la base de données TodoList...")
    print("=" * 50)

    try:
        clear_data()
        users = create_users()
        categories = create_categories(users)
        taches = create_taches(users, categories)
        create_sous_taches(taches)
        create_example_tasks_for_demo(users, categories)

        print("\n" + "=" * 50)
        print("Peuplement terminé avec succès !")
        print("\nStatistiques finals : ")
        print(f"    Utilisateurs : {User.objects.count()}")
        print(f"    Catégories : {Categorie.objects.count()}")
        print(f"    Tâches : {Tache.objects.count()}")
        print(f"    Sous-tâches : {SousTache.objects.count()}")

    except Exception as e:
        print(f"X Erreur lors du peuplement : {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    run_seed()