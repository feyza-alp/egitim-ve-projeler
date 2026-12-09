import json
import time


def kumeleri_oku(dosya_adi):
    with open(dosya_adi, "r", encoding="utf-8") as dosya:
        veri = json.load(dosya)

    kume_a = set(veri["liste_a"])
    kume_b = set(veri["liste_b"])
    return kume_a, kume_b


def islemleri_yap_ve_olcer(kume_a, kume_b):
    t1 = time.perf_counter()
    birlesim = kume_a | kume_b
    t2 = time.perf_counter()
    birlesim_sure = t2 - t1

    t1 = time.perf_counter()
    kesisim = kume_a & kume_b
    t2 = time.perf_counter()
    kesisim_sure = t2 - t1

    t1 = time.perf_counter()
    fark_a_b = kume_a - kume_b
    t2 = time.perf_counter()
    fark_a_b_sure = t2 - t1

    t1 = time.perf_counter()
    fark_b_a = kume_b - kume_a
    t2 = time.perf_counter()
    fark_b_a_sure = t2 - t1

    sonuclar = {
        "birlesim": sorted(list(birlesim)),
        "birlesim_sure_sn": birlesim_sure,
        "kesisim": sorted(list(kesisim)),
        "kesisim_sure_sn": kesisim_sure,
        "fark_a_eksi_b": sorted(list(fark_a_b)),
        "fark_a_eksi_b_sure_sn": fark_a_b_sure,
        "fark_b_eksi_a": sorted(list(fark_b_a)),
        "fark_b_eksi_a_sure_sn": fark_b_a_sure,
    }
    return sonuclar


def sonuclari_kaydet(cikti_dosyasi, sonuclar):
    with open(cikti_dosyasi, "w", encoding="utf-8") as dosya:
        json.dump(sonuclar, dosya, indent=4, ensure_ascii=False)


dosya_adi = input("Girdi JSON dosya adını girin (örnek: sayilar.json): ").strip()
cikti_dosyasi = input("Çıktı JSON dosya adını girin (örnek: sonuclar.json): ").strip()

try:
    a, b = kumeleri_oku(dosya_adi)
    sonuclar = islemleri_yap_ve_olcer(a, b)
    sonuclari_kaydet(cikti_dosyasi, sonuclar)

    print("\nİşlemler tamamlandı! Sonuçlar şu dosyaya kaydedildi:", cikti_dosyasi)
    print("Birleşim:", sonuclar["birlesim"], "| Süre:", sonuclar["birlesim_sure_sn"])
    print("Kesişim:", sonuclar["kesisim"], "| Süre:", sonuclar["kesisim_sure_sn"])
    print("Fark (A - B):", sonuclar["fark_a_eksi_b"], "| Süre:", sonuclar["fark_a_eksi_b_sure_sn"])
    print("Fark (B - A):", sonuclar["fark_b_eksi_a"], "| Süre:", sonuclar["fark_b_eksi_a_sure_sn"])
except FileNotFoundError:
    print("Hata: Belirtilen dosya bulunamadı. Dosya adını ve klasörü kontrol edin.")
