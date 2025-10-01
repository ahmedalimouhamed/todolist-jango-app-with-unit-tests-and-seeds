from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Count, Case, When, IntegerField
from django.utils import timezone
from .models import Tache, Categorie, SousTache
from .forms import FormulaireInscription, FormulaireTache, FormulaireCategorie, FormulaireSousTache, FormulaireFiltreTache
from datetime import timedelta

def accueil(request):
    if request.user.is_authenticated:
        return redirect('tableau_de_bord')
    return render(request, 'tasks/accueil.html')

def inscription(request):
    if request.user.is_authenticated:
        return redirect('tableau_de_bord')

    if request.method == "POST":
        form = FormulaireInscription(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Compte créé avec succès ! Bienvene dans votre espace tâches.')
            return redirect('tableau_de_bord')

    else:
        form = FormulaireInscription()

    return render(request, 'tasks/inscription.html', {'form': form})


@login_required
def tableau_de_bord(request):
    taches_total = Tache.objects.filter(utilisateur = request.user).count()
    taches_terminees = Tache.objects.filter(utilisateur = request.user, statut = 'termine').count()
    taches_importantes = Tache.objects.filter(utilisateur = request.user, est_important=True, statut__in=['a_faire', 'en_cours']).count()
    taches_en_retard = Tache.objects.filter(
        utilisateur = request.user,
        date_echeance__lt = timezone.now(),
        statut__in = ['a_faire', 'en_cours']
    ).count()
    taches_recentes = Tache.objects.filter(utilisateur = request.user).order_by('-date_creation')[:5]

    date_limite = timezone.now() + timedelta(days=7)
    taches_a_venir = Tache.objects.filter(
        utilisateur = request.user,
        date_echeance__range = [timezone.now(), date_limite],
        statut__in= ['a_faire', 'en_cours']
    ).order_by('date_echeance')[:5]

    context = {
        'taches_total' : taches_total,
        'taches_terminees' : taches_terminees,
        'taches_importantes' : taches_importantes,
        'tahes_en_retard' : taches_en_retard,
        'taches_recentes' : taches_recentes,
        'taches_a_venir' : taches_a_venir,
    }

    return render(request, 'tasks/tableau_de_bord.html', context)


@login_required
def liste_taches(request):
    taches = Tache.objects.filter(utilisateur = request.user)
    form_filtre = FormulaireFiltreTache(request.GET, utilisateur=request.user)

    if form_filtre.is_valid():
        if form_filtre.cleaned_data['statut']:
            taches = taches.filter(statut = form_filtre.cleaned_data['statut'])

        if form_filtre.cleaned_data['priorite']:
            taches = taches.filter(priorite = form_filtre.cleaned_data['priorite'])

        if form_filtre.cleaned_data['categorie']:
            taches = taches.filter(categorie = form_filtre.cleaned_data['categorie'])

        if form_filtre.cleaned_data['important']:
            taches = taches.filter(est_important = True)

        if form_filtre.cleaned_data['en_retard']:
            taches = taches.filter(date_echeance__lt = timezone.now(), statut__in = ['a_faire', 'en_cours'])

    tri = request.GET.get('tri', '-date_creation')

    if tri in ['titre', 'priorite', 'statut', 'date_echeance', 'date_creation']:
        taches = taches.order_by(tri)
    else:
        taches = taches.order_by('-date_creation')

    context = {
        'taches': taches,
        'form_filtre': form_filtre,
        'tri': tri,
    }

    return render(request, 'tasks/liste_taches.html', context)


@login_required
def detail_tache(request, pk):
    tache = get_object_or_404(Tache, pk=pk, utilisateur=request.user)

    # initialisation des formulaires par défaut
    form = FormulaireTache(instance=tache, utilisateur=request.user)
    form_sous_tache = FormulaireSousTache()

    if request.method == 'POST':
        if request.POST.get('form_type') == 'sous_tache':
            form_sous_tache = FormulaireSousTache(request.POST)
            if form_sous_tache.is_valid():
                sous_tache = form_sous_tache.save(commit=False)
                sous_tache.tache_principale = tache
                sous_tache.ordre = tache.sous_tache.count()
                sous_tache.save()
                messages.success(request, 'Sous-tache ajoutée!')
                return redirect('detail_tache', pk=tache.pk)
            else:
                print("Erreurs du formulaire SousTache:", form_sous_tache.errors)
        else:
            form = FormulaireTache(request.POST, instance=tache, utilisateur=request.user)
            if form.is_valid():
                form.save()
                messages.success(request, 'Tâche mise à jour avec succès')
                return redirect('detail_tache', pk=tache.pk)

    return render(request, 'tasks/detail_tache.html', {
        'tache': tache,
        'form': form,
        'form_sous_tache': form_sous_tache,
    })

@login_required
def creer_tache(request):
    if request.method == 'POST':
        form = FormulaireTache(request.POST, utilisateur=request.user)
        if form.is_valid():
            tache = form.save(commit = False)
            tache.utilisateur = request.user
            tache.save()
            messages.success(request, 'Tâche créée avec succès !')
            return redirect('detail_tache', pk=tache.pk)

    else:
        form = FormulaireTache(utilisateur = request.user)

    return render(request, 'tasks/creer_tache.html', {'form': form})


@login_required
def supprimer_tache(request, pk):
    tache = get_object_or_404(Tache, pk=pk, utilisateur=request.user)

    if request.method == 'POST':
        tache.delete()
        messages.success(request, 'Tâche supprimée avec succès!')

        return redirect('liste_taches')

    return render(request, 'tasks/supprimer_tache.html', {'tache': tache})


@login_required
def gerer_categories(request):
    categories = Categorie.objects.filter(utilisateur = request.user)

    if request.method == 'POST':
        form = FormulaireCategorie(request.POST)
        if form.is_valid():
            categorie = form.save(commit=False)
            categorie.utilisateur = request.user
            categorie.save()
            messages.success(request, 'Catégorie créée avec succès!')
            return redirect('gerer_categories')

    else:
        form = FormulaireCategorie()

    return render(request, 'tasks/gerer_categories.html', {
        'categories': categories,
        'form': form,
    })


@login_required
def supprimer_categorie(request, pk):
    categorie = get_object_or_404(Categorie, pk=pk, utilisateur=request.user)
    if request.method == 'POST':
        Tache.objects.filter(categorie=categorie).update(categorie=None)
        categorie.delete()
        messages.success(request, 'catégorie supprimée avec succès !')
        return redirect('gerer_categories')

    return render(request, 'tasks/supprimer_categorie.html', {'categorie': categorie})


@login_required
def toggle_sous_tache(request, pk):
    sous_tache = get_object_or_404(SousTache, pk=pk, tache_principale__utilisateur=request.user)
    sous_tache.complete = not sous_tache.complete
    sous_tache.save()
    return JsonResponse({'complete': sous_tache.complete})


@login_required
def update_statut_tache(request, pk):
    tache = get_object_or_404(Tache, pk=pk, utilisateur=request.user)
    nouveau_statut = request.POST.get('statut')

    if nouveau_statut in dict(Tache.STATUT_CHOICES):
        tache.statut = nouveau_statut
        tache.save()
        return JsonResponse({'success': True, 'statut': tache.statut})

    return JsonResponse({'success': False}, status=400)


@login_required
def update_progression(request, pk):
    tache = get_object_or_404(Tache, pk=pk, utilisateur=request.user)
    progression = request.POST.get('progression')

    try:
        progression = int(progression)
        if 0 <= progression <= 100:
            tache.pregression = progression
            if progression == 100:
                tache.statut = 'termine'

            tache.save()
            return JsonResponse({'success': True, 'progression': tache.pregression})
    except ValueError:
        pass

    return JsonResponse({'success': False}, status=400)
