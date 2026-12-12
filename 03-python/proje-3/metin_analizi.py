import re
import time
from collections import Counter
from pathlib import Path


def kelime_ayir(metin):
    # Harf ve rakam gruplarını kelime olarak ayırır
    return re.findall(r"[0-9A-Za-zÇçĞğİıÖöŞşÜü']+", metin)


def cumle_ayir(metin):
    # ., ! veya ? işaretlerine göre cümleleri ayırır
    return [c.strip() for c in re.split(r"[.!?]+", metin) if c.strip()]


def metni_analiz_et(metin):
    baslangic = time.perf_counter()

    kelimeler = kelime_ayir(metin)
    cumleler = cumle_ayir(metin)

    toplam_kelime = len(kelimeler)
    cumle_sayisi = len(cumleler)

    if toplam_kelime > 0:
        ortalama_uzunluk = round(sum(len(k) for k in kelimeler) / toplam_kelime, 2)
        sayac = Counter(k.lower() for k in kelimeler)
        en_sik_kelime, en_sik_adet = sayac.most_common(1)[0]
    else:
        ortalama_uzunluk = 0.0
        en_sik_kelime, en_sik_adet = "-", 0

    sure = time.perf_counter() - baslangic
    return {
        "toplam_kelime": toplam_kelime,
        "cumle_sayisi": cumle_sayisi,
        "ortalama_uzunluk": ortalama_uzunluk,
        "en_sik_kelime": en_sik_kelime,
        "en_sik_adet": en_sik_adet,
        "sure": sure,
    }


def ara_ve_degistir(metin, aranan, yeni_kelime=None):
    baslangic = time.perf_counter()

    desen = re.compile(rf"\b{re.escape(aranan)}\b", flags=re.IGNORECASE)
    bulunan_adet = len(desen.findall(metin))

    degisen_adet = 0
    guncel_metin = metin

    if yeni_kelime:
        guncel_metin, degisen_adet = desen.subn(yeni_kelime, metin)

    sure = time.perf_counter() - baslangic
    return guncel_metin, bulunan_adet, degisen_adet, sure


def main():
    klasor = Path(__file__).parent
    varsayilan_dosya = klasor / "ornek_metin.txt"

    dosya_girdisi = input(
        f"Metin dosyası (Boş bırakıp Enter'a basarsanız '{varsayilan_dosya.name}' kullanılır): "
    ).strip()

    dosya_yolu = Path(dosya_girdisi) if dosya_girdisi else varsayilan_dosya
    if not dosya_yolu.is_absolute() and not dosya_yolu.exists():
        aday = klasor / dosya_yolu
        if aday.exists():
            dosya_yolu = aday

    if not dosya_yolu.exists():
        print(f"Hata: '{dosya_yolu}' dosyası bulunamadı.")
        return

    with open(dosya_yolu, "r", encoding="utf-8") as f:
        metin = f.read()

    analiz = metni_analiz_et(metin)

    aranan = input("Aranacak kelimeyi girin: ").strip()
    degistir_istegi = input("Kelime değiştirilsin mi? (e/h): ").strip().lower()

    yeni_kelime = None
    if degistir_istegi == "e":
        yeni_kelime = input("Yeni kelimeyi girin: ").strip()

    guncel_metin, bulunan_adet, degisen_adet, islem_suresi = ara_ve_degistir(
        metin, aranan, yeni_kelime
    )

    rapor = (
        f"Kaynak Dosya: {dosya_yolu.name}\n"
        f"Toplam Kelime Sayısı: {analiz['toplam_kelime']}\n"
        f"Cümle Sayısı: {analiz['cumle_sayisi']}\n"
        f"Ortalama Kelime Uzunluğu: {analiz['ortalama_uzunluk']}\n"
        f"En Sık Kullanılan Kelime: {analiz['en_sik_kelime']} ({analiz['en_sik_adet']} kez)\n"
        f"Aranan Kelime: '{aranan}' -> Bulunan Adet: {bulunan_adet}\n"
        f"Değiştirilen Kelime Sayısı: {degisen_adet}\n"
        f"Analiz Süresi: {analiz['sure']:.6f} sn\n"
        f"Arama/Değiştirme Süresi: {islem_suresi:.6f} sn\n"
    )

    rapor_yolu = klasor / "operation_report.txt"
    with open(rapor_yolu, "w", encoding="utf-8") as f:
        f.write(rapor)

    if yeni_kelime:
        guncel_yolu = klasor / "guncel_metin.txt"
        with open(guncel_yolu, "w", encoding="utf-8") as f:
            f.write(guncel_metin)

    print("\n--- ÖZET RAPOR ---")
    print(rapor)
    print("Rapor 'operation_report.txt' dosyasına kaydedildi.")


if __name__ == "__main__":
    main()