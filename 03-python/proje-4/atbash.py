import time
from pathlib import Path

TURKCE_ALFABE = "abcçdefgğhıijklmnoöprsştuüvyz"


def atbash_harita_olustur(alfabe):
    # Alfabenin başını sonuyla, sonunu başıyla eşleştirir.
    ters = alfabe[::-1]
    harita = {}
    for kucuk_kaynak, kucuk_hedef in zip(alfabe, ters):
        harita[kucuk_kaynak] = kucuk_hedef
        harita[kucuk_kaynak.upper()] = kucuk_hedef.upper()
    return harita


HARITA = atbash_harita_olustur(TURKCE_ALFABE)


def atbash_donustur(metin):
    baslangic = time.perf_counter()
    sonuc = []

    for karakter in metin:
        if karakter in HARITA:
            sonuc.append(HARITA[karakter])
        else:
            # Boşluk, rakam ve noktalama işaretleri olduğu gibi korunur
            sonuc.append(karakter)

    sure = time.perf_counter() - baslangic
    return "".join(sonuc), sure


def main():
    klasor = Path(__file__).parent
    varsayilan_giris = klasor / "giris.txt"

    print("1 - Metni Şifrele")
    print("2 - Şifreli Metni Çöz")
    secim = input("İşlem seçin (1/2): ").strip()

    if secim not in ("1", "2"):
        print("Geçersiz seçim. Lütfen 1 veya 2 girin.")
        return

    dosya_girdisi = input(
        f"Kaynak dosya adı (Boş bırakılırsa '{varsayilan_giris.name}' kullanılır): "
    ).strip()

    kaynak_yolu = Path(dosya_girdisi) if dosya_girdisi else varsayilan_giris
    if not kaynak_yolu.is_absolute() and not kaynak_yolu.exists():
        aday = klasor / kaynak_yolu
        if aday.exists():
            kaynak_yolu = aday

    if not kaynak_yolu.exists():
        print(f"Hata: '{kaynak_yolu}' dosyası bulunamadı.")
        return

    with open(kaynak_yolu, "r", encoding="utf-8") as f:
        metin = f.read()

    donusen_metin, sure = atbash_donustur(metin)

    if secim == "1":
        cikti_yolu = klasor / "sifreli.txt"
        islem_adi = "Şifreleme"
    else:
        cikti_yolu = klasor / "cozulmus.txt"
        islem_adi = "Çözme"

    with open(cikti_yolu, "w", encoding="utf-8") as f:
        f.write(donusen_metin)

    sure_rapor_yolu = klasor / "sure_kaydi.txt"
    with open(sure_rapor_yolu, "a", encoding="utf-8") as f:
        f.write(
            f"İşlem: {islem_adi} | Kaynak: {kaynak_yolu.name} -> Çıktı: {cikti_yolu.name} | Süre: {sure:.6f} sn\n"
        )

    print(f"\n{islem_adi} tamamlandı ({sure:.6f} sn).")
    print(f"Çıktı dosyası: {cikti_yolu.name}")
    print("\n--- SONUÇ METNİ ---")
    print(donusen_metin)


if __name__ == "__main__":
    main()