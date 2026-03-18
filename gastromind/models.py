from django.db import models
from django.contrib.auth.models import User


class FoodItem(models.Model):
    KATEGORILER = [
        ('ANA', 'Ana Yemek'),
        ('SALATA', 'Salata'),
        ('APERATIF', 'Aperatif'),
        ('ICECEK', 'İçecek'),
        ('TATLI', 'Tatlı'),
    ]
    ad = models.CharField(max_length=200)
    kategori = models.CharField(max_length=50, choices=KATEGORILER)
    aciklama = models.TextField(blank=True)
    tat_profili = models.CharField(max_length=200, help_text="Örn: acı, ekşi, baharatlı")
    mutfak = models.CharField(max_length=100, help_text="Örn: İtalyan, Türk")

    def __str__(self):
        return f"{self.ad} ({self.mutfak})"


class GastronomyRule(models.Model):
    anahtar_kelime = models.CharField(max_length=100)
    uyumlu_eslikciler = models.TextField(help_text="Virgülle ayırarak yazın")

    def __str__(self):
        return self.anahtar_kelime


class Synonym(models.Model):
    ana_kelime = models.CharField(max_length=100)
    es_anlamlilar = models.TextField(help_text="Virgülle ayırarak yazın")

    def __str__(self):
        return self.ana_kelime

class SavedMenu(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="menus")
    prompt = models.TextField() # Kullanıcının yazdığı istek
    menu_content = models.JSONField() # Oluşturulan menüyü JSON olarak saklar
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.created_at.strftime('%Y-%m-%d')}"
