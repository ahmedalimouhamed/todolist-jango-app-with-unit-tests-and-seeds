from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.accueil, name='accueil'),
    path('inscription/', views.inscription, name='inscription'),
    path('connexion/', auth_views.LoginView.as_view(template_name='tasks/connexion.html'), name='connexion'),
    path('deconnexion/', auth_views.LogoutView.as_view(), name='deconnexion'),

    path('tableau-de-bord/', views.tableau_de_bord, name='tableau_de_bord'),

    path('taches/', views.liste_taches, name='liste_taches'),
    path('taches/creer/', views.creer_tache, name='creer_tache'),
    path('taches/<int:pk>/', views.detail_tache, name='detail_tache'),
    path('taches/<int:pk>/supprimer', views.supprimer_tache, name='supprimer_tache'),

    path('categories/', views.gerer_categories, name='gerer_categories'),
    path('categories/<int:pk>/supprimer/', views.supprimer_categorie, name='supprimer_categorie'),

    path('api/sous-tache/<int:pk>/statut/', views.toggle_sous_tache, name='toggle_sous_tache'),
    path('api/tache/<int:pk>/statut/', views.update_statut_tache, name='update_statut_tache'),
    path('api/tache/<int:pk>/progression/', views.update_progression, name='update_progression'),
]