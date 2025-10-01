from django.contrib import admin
from .models import Categorie, Tache, SousTache

@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ['nom', 'couleur', 'utilisateur']
    list_filter = ['utilisateur']
    search_fields = ['nom']

@admin.register(Tache)
class TacheAdmin(admin.ModelAdmin):
    list_display = ['titre', 'utilisateur', 'statut', 'priorite', 'categorie', 'date_echeance', 'est_important']
    listt_filter = ['statut', 'priorite', 'categorie', 'est_important', 'date_creation']
    search_fields = ['titre', 'description']
    readonly_fields = ['date_creation']

@admin.register(SousTache)
class SousTacheAdmin(admin.ModelAdmin):
    list_display = ['titre', 'tache_principale', 'complete', 'ordre']
    list_filter = ['complete']
    search_fields = ['titre']
