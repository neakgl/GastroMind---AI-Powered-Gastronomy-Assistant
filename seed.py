import os
import django

# Django ayarlarını yükle
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'finalproject.settings')
django.setup()

from gastromind.models import FoodItem, Synonym, GastronomyRule

def run_seed():
    print("Veritabanı temizleniyor...")
    FoodItem.objects.all().delete()
    Synonym.objects.all().delete()
    GastronomyRule.objects.all().delete()

    print("Yemekler ekleniyor...")
    yemekler = [
        # --- ANA YEMEKLER ---
        {"ad": "Adana Kebap", "kategori": "ANA", "mutfak": "Türk", "tat_profili": "acı, baharatlı, etli, yağlı", "aciklama": "Zırhla çekilmiş kuzu eti, kömür ateşinde."},
        {"ad": "Izgara Somon", "kategori": "ANA", "mutfak": "Deniz Ürünleri", "tat_profili": "hafif, tuzlu, sağlıklı, omega3", "aciklama": "Limon soslu ızgara somon fileto."},
        {"ad": "Pizza Margherita", "kategori": "ANA", "mutfak": "İtalyan", "tat_profili": "hamur, peynirli, domatesli, vejetaryen", "aciklama": "Mozzarella peyniri ve domates soslu ince hamur."},
        {"ad": "Karnıyarık", "kategori": "ANA", "mutfak": "Türk", "tat_profili": "patlıcan, kıymalı, yağlı, geleneksel", "aciklama": "Kıyma ile doldurulmuş fırınlanmış patlıcan."},
        {"ad": "Mantı", "kategori": "ANA", "mutfak": "Türk", "tat_profili": "hamur, yoğurtlu, sarımsaklı, kıymalı", "aciklama": "Sarımsaklı yoğurt ve salça soslu kayseri mantısı."},
        {"ad": "Sebzeli Noodle", "kategori": "ANA", "mutfak": "Asya", "tat_profili": "soya soslu, tuzlu, sebzeli, vegan", "aciklama": "Wok tavada sotelenmiş mevsim sebzeli noodle."},
        {"ad": "Risotto", "kategori": "ANA", "mutfak": "İtalyan", "tat_profili": "kremalı, mantarlı, pirinç, yumuşak", "aciklama": "Porçini mantarlı ve parmesanlı risotto."},
        {"ad": "Falafel Tabağı", "kategori": "ANA", "mutfak": "Ortadoğu", "tat_profili": "nohut, baharatlı, kızartma, vegan, glutensiz", "aciklama": "Humus yatağında kızarmış nohut köfteleri."},

        # --- SALATALAR ---
        {"ad": "Gavurdağı Salatası", "kategori": "SALATA", "mutfak": "Türk", "tat_profili": "ekşi, cevizli, nar ekşili, taze", "aciklama": "İnce kıyılmış domates, soğan ve bol ceviz."},
        {"ad": "Sezar Salata", "kategori": "SALATA", "mutfak": "Dünya", "tat_profili": "kremalı, tavuklu, krutonlu", "aciklama": "Izgara tavuk dilimleri ve parmesan peyniri."},
        {"ad": "Roka Salatası", "kategori": "SALATA", "mutfak": "Akdeniz", "tat_profili": "ekşi, taze, hafif", "aciklama": "Domates, parmesan ve balzamik soslu roka."},
        {"ad": "Kinoa Salatası", "kategori": "SALATA", "mutfak": "Modern", "tat_profili": "hafif, diyet, sağlıklı, glutensiz", "aciklama": "Haşlanmış kinoa, avokado ve yeşillikler."},

        # --- APERATİFLER ---
        {"ad": "Mercimek Çorbası", "kategori": "APERATIF", "mutfak": "Türk", "tat_profili": "sıcak, sıvı, bakliyat, limonlu", "aciklama": "Süzme mercimek çorbası, kıtır ekmek ile."},
        {"ad": "Humus", "kategori": "APERATIF", "mutfak": "Ortadoğu", "tat_profili": "tahinli, sarımsaklı, meze, vegan", "aciklama": "Zeytinyağı ve kimyon ile servis edilen nohut ezmesi."},
        {"ad": "Bruschetta", "kategori": "APERATIF", "mutfak": "İtalyan", "tat_profili": "kıtır, domatesli, sarımsaklı", "aciklama": "Kızarmış ekmek üzerine domates ve fesleğen."},

        # --- TATLILAR ---
        {"ad": "Fıstıklı Baklava", "kategori": "TATLI", "mutfak": "Türk", "tat_profili": "şerbetli, çok tatlı, fıstıklı, hamur", "aciklama": "Gaziantep usulü bol fıstıklı baklava."},
        {"ad": "Sütlaç", "kategori": "TATLI", "mutfak": "Türk", "tat_profili": "sütlü, hafif, pirinçli", "aciklama": "Fırınlanmış, üzeri kızarmış sütlü tatlı."},
        {"ad": "Tiramisu", "kategori": "TATLI", "mutfak": "İtalyan", "tat_profili": "kahveli, kremalı, kakao", "aciklama": "Mascarpone peyniri ve espresso ile yapılan klasik tatlı."},
        {"ad": "Meyve Tabağı", "kategori": "TATLI", "mutfak": "Genel", "tat_profili": "taze, meyveli, hafif, şekersiz, glutensiz", "aciklama": "Mevsim meyvelerinden oluşan karışık tabak."},

        # --- İÇECEKLER ---
        {"ad": "Ayran", "kategori": "ICECEK", "mutfak": "Türk", "tat_profili": "yoğurtlu, tuzlu, ferahlatıcı", "aciklama": "Bol köpüklü yayık ayranı."},
        {"ad": "Şalgam Suyu", "kategori": "ICECEK", "mutfak": "Türk", "tat_profili": "ekşi, acı, fermente", "aciklama": "Adana usulü acılı şalgam."},
        {"ad": "Kola", "kategori": "ICECEK", "mutfak": "Global", "tat_profili": "gazlı, şekerli, soğuk", "aciklama": "Buzlu cola."},
        {"ad": "Türk Kahvesi", "kategori": "ICECEK", "mutfak": "Türk", "tat_profili": "sıcak, kafein, acı", "aciklama": "Çifte kavrulmuş orta şekerli kahve."},
    ]

    for data in yemekler:
        FoodItem.objects.create(**data)

    print("Synonym (Eş Anlamlılar) ekleniyor...")
    synonyms = [
        {"ana_kelime": "glutensiz", "es_anlamlilar": "çölyak, unsuz, hamursuz, bugdaysiz"},
        {"ana_kelime": "vejetaryen", "es_anlamlilar": "etsiz, sebze, vegan, bitkisel"},
        {"ana_kelime": "hafif", "es_anlamlilar": "diyet, kalorisiz, saglikli, yagsiz, fit"},
        {"ana_kelime": "acı", "es_anlamlilar": "baharatlı, yakıcı, isot, pul biber, meksika"},
        {"ana_kelime": "tatlı", "es_anlamlilar": "şekerli, çikolatalı, kriz, tatli"},
        {"ana_kelime": "et", "es_anlamlilar": "kıyma, kebap, köfte, bonfile, kuşbaşı, antrikot, döner, biftek, kuzu, dana"},
    ]
    for data in synonyms:
        Synonym.objects.create(**data)

    print("Gastronomy Kuralları ekleniyor...")
    kurallar = [
        {"anahtar_kelime": "kebap", "uyumlu_eslikciler": "ayran, şalgam, gavurdağı, humus, ezme, künefe"},
        {"anahtar_kelime": "balık", "uyumlu_eslikciler": "roka, helva, limon, şarap, mısır ekmeği"},
        {"anahtar_kelime": "pizza", "uyumlu_eslikciler": "kola, şarap, patates, tiramisu, sufle"},
        {"anahtar_kelime": "hamburger", "uyumlu_eslikciler": "patates, kola, bira, soğan halkası"},
        {"anahtar_kelime": "makarna", "uyumlu_eslikciler": "şarap, kola, tiramisu, sezar salata"},
        {"anahtar_kelime": "köfte", "uyumlu_eslikciler": "piyaz, ayran, patates, sütlaç"},
    ]
    for data in kurallar:
        GastronomyRule.objects.create(**data)

    print("✅ Başarıyla tamamlandı! Veritabanı doldu.")

if __name__ == '__main__':
    run_seed()
