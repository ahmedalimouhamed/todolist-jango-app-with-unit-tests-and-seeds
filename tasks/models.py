from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.urls import reverse
from django.core.validators import MinValueValidator, MaxValueValidator

class Categorie(models.Model):
    nom = models.CharField(max_length=100)
    couleur = models.CharField(max_length=7, default="#007bff")
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE)

    class Meta:
        unique_together = ['nom', 'utilisateur']
        ordering = ['nom']

    def __str__(self):
        return self.nom

class Tache(models.Model):
    PRIORITE_CHOICES = [
        ('faible', 'Faible'),
        ('moyenne', 'Moyenne'),
        ('haute', 'Haute'),
        ('urgente', 'Urgente'),
    ]

    STATUT_CHOICES = [
        ('a_faire', 'A faire'),
        ('en_cours', 'En Cours'),
        ('termine', 'Terminé'),
        ('reporte', 'Réporté'),
    ]

    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE)
    titre = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    categorie = models.ForeignKey(Categorie, on_delete=models.SET_NULL, null=True, blank=True)
    priorite = models.CharField(max_length=20, choices=PRIORITE_CHOICES, default='moyenne')
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='a_faire')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_echeance = models.DateTimeField(null=True, blank=True)
    date_accomplissement = models.DateTimeField(null=True, blank=True)
    est_important = models.BooleanField(default=False)
    progression = models.IntegerField(
        default = 0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )

    class Meta:
        ordering = ['-date_creation']
        indexes = [
            models.Index(fields=['utilisateur', 'statut']),
            models.Index(fields=['date_echeance']),
        ]

    def __str__(self):
        return self.titre

    def get_absolute_url(self):
        return reverse('detail_tache', kwargs={'pk': self.pk})

    def est_en_retard(self):
        if self.date_echeance and self.statut != 'termine':
            return timezone.now() > self.date_echeance
        return False

    def jours_restants(self):
        if self.date_echeance and not self.date_accomplissement:
            delta = self.date_echeance - timezone.now()
            return max(0, delta.days)
        return None

    def sauvgarder(self, *args, **kwargs):
        if self.statut == 'termine' and not self.date_accomplissement:
            self.date_accomplissement = timezone.now()
            self.progression = 100
        elif self.statut != 'termine' and self.date_accomplissement:
            self.date_accomplissement = None
        super().save(*args, **kwargs)


class SousTache(models.Model):
    tache_principale = models.ForeignKey(Tache, on_delete=models.CASCADE, related_name='sous_tache')
    titre = models.CharField(max_length=200)
    complete = models.BooleanField(default=False)
    ordre = models.IntegerField(default=0)

    class Meta:
        ordering = ['ordre']

    def __str__(self):
        return self.titre