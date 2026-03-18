import json
import re
import random
from django.shortcuts import render
from django.http import JsonResponse, HttpResponseRedirect
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.db.models import Q
from django.contrib.auth.models import User 
from django.contrib.auth.decorators import login_required
from .models import FoodItem, GastronomyRule, Synonym, SavedMenu



def menuyu_olustur(kullanici_cumlesi):
    cumle = kullanici_cumlesi.lower()
    ham_kelimeler = re.findall(r'\w+', cumle)

    aranan_kelimeler = []
    yasakli_kelimeler = []

    olumsuz_ekler = ['siz', 'sız', 'suz', 'süz', 'me', 'ma']

    negatif_belirtecler = [
        'istemiyorum', 'olmasın', 'sevmem', 'yok', 'hariç', 'olmayan', 'dışında', 'kalsın', 'tüketmem'
    ]

    gereksiz_kelimeler = [
        'ben', 'benim', 'canım', 'bir', 'istiyor', 'istiyorum', 'şey', 'içinde',
        'geçen', 'olsun', 'yemek', 'var', 'mı', 'kadar', 'tane',
        've', 'ile', 'da', 'de', 'dahi', 'ama', 'fakat', 'lakin', 'ise', 'yanında', 'bana', 'getir',
        'diyetteyim', 'rejimdeyim', 'kiloluyum'
    ]

    korunacak_kelimeler = ['glutensiz', 'sekersiz', 'tuzsuz', 'yagsiz', 'laktozsuz', 'vejetaryen']

    for i, kelime in enumerate(ham_kelimeler):

        if kelime in korunacak_kelimeler:
            aranan_kelimeler.append(kelime)
            continue # Döngünün kalanına girmeden bir sonraki kelimeye geç

        # 1. Olumsuz Ek Kontrolü (Artık glutensiz buraya takılmayacak)
        if any(kelime.endswith(ek) for ek in olumsuz_ekler):
            kok = kelime[:-3]
            if len(kok) > 2: yasakli_kelimeler.append(kok)
            continue

        # 2. Olumsuz Kelime Kontrolü
        if kelime in negatif_belirtecler:
            if i > 0:
                onceki_kelime = ham_kelimeler[i-1]
                if onceki_kelime not in gereksiz_kelimeler:
                    yasakli_kelimeler.append(onceki_kelime)
                    if onceki_kelime in aranan_kelimeler: aranan_kelimeler.remove(onceki_kelime)
            continue

        # 3. Temiz Kelimeyi Al
        if kelime not in gereksiz_kelimeler and kelime not in negatif_belirtecler:
            aranan_kelimeler.append(kelime)

    tum_es_anlamlilar = Synonym.objects.all()
    synonym_dict = {}
    for obj in tum_es_anlamlilar:
        kelime_listesi = [x.strip() for x in obj.es_anlamlilar.split(',')]
        synonym_dict[obj.ana_kelime] = kelime_listesi

    eklenecekler = []
    for kelime in aranan_kelimeler:
        if kelime in synonym_dict:
            eklenecekler.extend(synonym_dict[kelime])

    aranan_kelimeler.extend(eklenecekler)
    aranan_kelimeler = list(set(aranan_kelimeler))

    istek_query = Q()
    for istek in aranan_kelimeler:
        istek_query |= (
            Q(ad__icontains=istek) |
            Q(aciklama__icontains=istek) |
            Q(tat_profili__icontains=istek) |
            Q(mutfak__icontains=istek)
        )

    yasak_query = Q()
    for yasak in yasakli_kelimeler:
        yasak_query |= (
            Q(ad__icontains=yasak) |
            Q(aciklama__icontains=yasak) |
            Q(tat_profili__icontains=yasak)
        )

    tum_kurallar = GastronomyRule.objects.all()
    gastronomi_rehberi = {}
    for kural in tum_kurallar:
        temiz_liste = [x.strip() for x in kural.uyumlu_eslikciler.split(',')]
        gastronomi_rehberi[kural.anahtar_kelime] = temiz_liste

    onerilen_menu = {}
    kategoriler = ['ANA', 'SALATA', 'APERATIF', 'ICECEK', 'TATLI']

    kategori_anahtar_kelimeleri = {
        'ANA': ['ana', 'yemek', 'karın', 'açlık', 'öğün'],
        'TATLI': ['tatlı', 'kriz', 'şeker'],
        'ICECEK': ['içecek', 'meşrubat', 'sıvı', 'içki', 'kola', 'ayran', 'su'],
        'SALATA': ['salata', 'yeşillik', 'ot'],
        'APERATIF': ['aperatif', 'atıştırmalık', 'meze', 'ara', 'başlangıç']
    }

    secilen_ana_yemek_metni = ""
    secilen_ana_yemek_mutfagi = ""

    kati_kurallar = ['glutensiz', 'vegan', 'vejetaryen', 'diyet', 'vejeteryen', 'vejateryen']
    # Artık "glutensiz" kelimesi silinmeyeceği için burası DOLU gelecek
    aktif_kisitlamalar = [k for k in aranan_kelimeler if k in kati_kurallar]

    for kat in kategoriler:
        bu_kategorinin_kelimeleri = kategori_anahtar_kelimeleri.get(kat, [])
        if any(kelime in yasakli_kelimeler for kelime in bu_kategorinin_kelimeleri):
            onerilen_menu[kat] = None
            continue

        if yasakli_kelimeler:
            adaylar = FoodItem.objects.filter(
                Q(kategori=kat) & (~yasak_query | istek_query)
            )
        else:
            adaylar = FoodItem.objects.filter(kategori=kat)

        if aktif_kisitlamalar:
            for kisit in aktif_kisitlamalar:
                adaylar = adaylar.filter(
                    Q(ad__icontains=kisit) |
                    Q(aciklama__icontains=kisit) |
                    Q(tat_profili__icontains=kisit)
                )

        if not adaylar.exists():
            onerilen_menu[kat] = None
            continue

        liderler_tablosu = []
        max_puan = -1

        for yemek in adaylar:
            data_text = f"{yemek.ad} {yemek.aciklama} {yemek.tat_profili} {yemek.mutfak}".lower()

            puan = 0
            sebep = []

            # 1. İstek
            ozel_istek_mi = False
            for istek in aranan_kelimeler:
                if istek in data_text:
                    puan += 1000
                    sebep.append(f"Özel İstek: '{istek}'")
                    ozel_istek_mi = True
                    break

            if not ozel_istek_mi:
                kural_uyumu_var = False

                # 2. Gastronomi Kuralı
                if secilen_ana_yemek_metni and kat != 'ANA':
                    for anahtar, eslikciler in gastronomi_rehberi.items():
                        if anahtar in secilen_ana_yemek_metni:
                            for index, eslikci in enumerate(eslikciler):
                                if eslikci in data_text:
                                    uyum_puani = 100 - (index * 20)
                                    if uyum_puani < 20: uyum_puani = 20
                                    puan += uyum_puani
                                    sebep.append(f"Uyumlu ({eslikci})")
                                    kural_uyumu_var = True

                # 3. Mutfak Uyumu
                if secilen_ana_yemek_mutfagi and kat != 'ANA':
                    if yemek.mutfak == secilen_ana_yemek_mutfagi:
                        ek_puan = 10 if kural_uyumu_var else 50
                        puan += ek_puan
                        sebep.append(f"Mutfak Uyumu ({yemek.mutfak})")

            puan += 1

            if puan > max_puan:
                max_puan = puan
                liderler_tablosu = [{'yemek': yemek, 'sebep': sebep, 'skor': puan}]
            elif puan == max_puan:
                liderler_tablosu.append({'yemek': yemek, 'sebep': sebep, 'skor': puan})


        if liderler_tablosu:
            kazanan_data = random.choice(liderler_tablosu)
            kazanan_yemek = kazanan_data['yemek']

            if kazanan_data['sebep']:
                temiz_sebepler = list(set(kazanan_data['sebep']))
                kazanan_yemek.secilme_nedeni = f"{', '.join(temiz_sebepler)} (Puan: {kazanan_data['skor']})"
            else:
                kazanan_yemek.secilme_nedeni = "Şefin Önerisi"

            onerilen_menu[kat] = kazanan_yemek

            if kat == 'ANA':
                secilen_ana_yemek_metni = f"{kazanan_yemek.ad} {kazanan_yemek.mutfak} {kazanan_yemek.aciklama}".lower()
                secilen_ana_yemek_mutfagi = kazanan_yemek.mutfak
        else:
            onerilen_menu[kat] = None

    return onerilen_menu

# === VIEWS ===

def index(request):
    return render(request, "gastromind/index.html")

@csrf_exempt
def api_generate_menu(request):
    if request.method == "POST":
        data = json.loads(request.body)
        prompt = data.get("prompt", "")

        raw_menu = menuyu_olustur(prompt)

        json_menu = {}
        for k, v in raw_menu.items():
            if v:
                json_menu[k] = {
                    "ad": v.ad,
                    "aciklama": v.aciklama,
                    "mutfak": v.mutfak,
                    "neden": getattr(v, 'secilme_nedeni', 'Şefin Önerisi')
                }
            else:
                json_menu[k] = None

        return JsonResponse({"status": "success", "menu": json_menu})

    return JsonResponse({"error": "POST required"}, status=400)

@csrf_exempt
def api_save_menu(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Giriş gerekli"}, status=401)

    if request.method == "POST":
        data = json.loads(request.body)

        SavedMenu.objects.create(
            user=request.user,
            prompt=data.get("prompt"),
            menu_content=data.get("menu")
        )
        return JsonResponse({"status": "saved"})

    return JsonResponse({"error": "POST required"}, status=400)

def login_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "gastromind/login.html", {
                "message": "Geçersiz kullanıcı adı veya şifre."
            })
    return render(request, "gastromind/login.html")

def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))

def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]

        if password != confirmation:
            return render(request, "gastromind/register.html", {
                "message": "Şifreler eşleşmiyor."
            })

        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "gastromind/register.html", {
                "message": "Bu kullanıcı adı zaten alınmış."
            })

        login(request, user)
        return HttpResponseRedirect(reverse("index"))

    return render(request, "gastromind/register.html")

@login_required
def saved_menus(request):
    menus = SavedMenu.objects.filter(user=request.user).order_by('-created_at')
    return render(request, "gastromind/saved_menus.html", {
        "menus": menus
    })

@csrf_exempt
def api_delete_menu(request, menu_id):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Yetkisiz işlem"}, status=401)

    if request.method == "DELETE":
        try:
            menu = SavedMenu.objects.get(id=menu_id, user=request.user)
            menu.delete()
            return JsonResponse({"status": "deleted"})
        except SavedMenu.DoesNotExist:
            return JsonResponse({"error": "Menü bulunamadı veya size ait değil"}, status=404)

    return JsonResponse({"error": "Hatalı istek"}, status=400)
