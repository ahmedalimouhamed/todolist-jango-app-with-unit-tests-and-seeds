from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Tache, Categorie, SousTache
from django.utils import timezone
class FormulaireInscription(UserCreationForm):
    email = forms.EmailField(
        required = True,
        widget = forms.EmailInput(attrs = {'class' : 'form-control', 'placeholder' : 'Votre email'})
    )

    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom d\'utilisateur'})
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class' : 'form-control', 'placeholder': 'Mot de passe'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirmation du mot de passe'})


class FormulaireTache(forms.ModelForm):
    date_echeance = forms.DateTimeField(
        required = False,
        widget = forms.DateTimeInput(attrs = {
            'type' : 'datetime-local',
            'class' : 'form-control'
        }),
        input_formats = ['%Y-%m-%dT%H:%M'],
    )

    class Meta:
        model = Tache
        fields = [
            'titre',
            'description',
            'categorie',
            'priorite',
            'statut',
            'date_echeance',
            'est_important',
            'progression'
        ]
        widgets = {
            'titre' : forms.TextInput(attrs = {'class': 'form-control'}),
            'description' : forms.Textarea(attrs = {'class': 'form-control', 'rows': 4}),
            'categorie' : forms.Select(attrs = {'class': 'form-control'}),
            'priorite' : forms.Select(attrs = {'class': 'form-control'}),
            'statut' : forms.Select(attrs = {'class': 'form-control'}),
            'est_important' : forms.CheckboxInput(attrs = {'class': 'form-check-input'}),
            'progression' : forms.NumberInput(attrs = {'class': 'form-control', 'min': '0', 'max': '100'}),
        }

    def __init__(self, *args, **kwargs):
        self.utilisateur = kwargs.pop('utilisateur', None)
        super().__init__(*args, **kwargs)
        if self.utilisateur:
            self.fields['categorie'].queryset = Categorie.objects.filter(utilisateur = self.utilisateur)

class FormulaireCategorie(forms.ModelForm):
    class Meta:
        model = Categorie
        fields = ['nom', 'couleur']
        widgets = {
            'nom' : forms.TextInput(attrs = {'class': 'form-control'}),
            'couleur' : forms.TextInput(attrs = {'type': 'color', 'class': 'form-control form-control-color'}),
        }


class FormulaireSousTache(forms.ModelForm):
    class Meta:
        model = SousTache
        fields = ['titre']
        widgets = {
            'titre': forms.TextInput(attrs = {
                'class' : 'form-control',
                'placeholder' : 'Nouvelle sours-tâche...',
            })
        }


class FormulaireFiltreTache(forms.Form):
    STATUT_CHOICES = [('', 'Tous les statuts')] + Tache.STATUT_CHOICES
    PRIORITE_CHOICES = [('', 'Toutes les priorities')] + Tache.PRIORITE_CHOICES

    statut = forms.ChoiceField(
        choices = STATUT_CHOICES,
        required = False,
        widget = forms.Select(attrs = {'class': 'form-control'})
    )
    priorite = forms.ChoiceField(
        choices = PRIORITE_CHOICES,
        required = False,
        widget = forms.Select(attrs = {'class': 'form-control'})
    )
    categorie = forms.ModelChoiceField(
        queryset = Categorie.objects.none(),
        required = False,
        widget = forms.Select(attrs = {'class': 'form-control'})
    )
    important = forms.BooleanField(
        required = False,
        label = 'Important seulement',
        widget = forms.CheckboxInput(attrs = {'class': 'form-check-input'}),
    )
    en_retard = forms.BooleanField(
        required = False,
        label = 'En retard seulement',
        widget = forms.CheckboxInput(attrs = {'class': 'form-check-input'}),
    )

    def __init__(self, *args, **kwargs):
        utilisateur = kwargs.pop('utilisateur')
        super().__init__(*args, **kwargs)
        self.fields['categorie'].queryset = Categorie.objects.filter(utilisateur = utilisateur)
