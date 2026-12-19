import json
from pathlib import Path
import zmq

DOSYA = Path(__file__).resolve().parent / "ornek.json"


def oku():
    if not DOSYA.exists():
        veri = {"kitaplar": [], "odunc": []}
        yaz(veri)
        return veri
    with open(DOSYA, "r", encoding="utf-8") as f:
        return json.load(f)


def yaz(veri):
    with open(DOSYA, "w", encoding="utf-8") as f:
        json.dump(veri, f, indent=4, ensure_ascii=False)


def main():
    ctx = zmq.Context()
    sock = ctx.socket(zmq.REP)
    sock.bind("tcp://*:5555")
    print("Sunucu çalışıyor...")

    while True:
        ham = sock.recv_string()
        try:
            istek = json.loads(ham)
        except json.JSONDecodeError:
            sock.send_string(json.dumps({"ok": False, "mesaj": "Geçersiz JSON"}, ensure_ascii=False))
            continue

        islem = istek.get("islem")
        veri = oku()
        kitaplar = veri.setdefault("kitaplar", [])
        odunc = veri.setdefault("odunc", [])

        if islem == "LISTELE":
            yanit = {"ok": True, "mesaj": "Listelendi", "veri": kitaplar}

        elif islem == "ARA":
            q = str(istek.get("ara", "")).strip().lower()
            bulunan = [k for k in kitaplar if q in k["ad"].lower() or q in k["yazar"].lower()]
            yanit = {"ok": True, "mesaj": f"{len(bulunan)} kitap bulundu", "veri": bulunan}

        elif islem == "EKLE":
            ad = str(istek.get("ad", "")).strip()
            yazar = str(istek.get("yazar", "")).strip()
            isbn = str(istek.get("isbn", "")).strip()
            try:
                adet = int(istek.get("adet", 0))
            except (TypeError, ValueError):
                adet = 0

            if not ad or not yazar or not isbn or adet <= 0:
                yanit = {"ok": False, "mesaj": "Ad, yazar, ISBN ve pozitif adet girin"}
            else:
                kitaplar.append({"ad": ad, "yazar": yazar, "isbn": isbn, "adet": adet})
                yaz(veri)
                yanit = {"ok": True, "mesaj": "Kitap eklendi"}

        elif islem == "ODUNC_AL":
            isbn = str(istek.get("isbn", "")).strip()
            kisi = str(istek.get("kisi", "")).strip()
            kitap = next((k for k in kitaplar if k["isbn"] == isbn), None)
            if not kitap or not kisi:
                yanit = {"ok": False, "mesaj": "ISBN veya kişi eksik"}
            elif kitap["adet"] <= 0:
                yanit = {"ok": False, "mesaj": "Stokta kitap yok"}
            else:
                kitap["adet"] -= 1
                odunc.append({"isbn": isbn, "kisi": kisi})
                yaz(veri)
                yanit = {"ok": True, "mesaj": "Ödünç verildi"}

        elif islem == "IADE_ET":
            isbn = str(istek.get("isbn", "")).strip()
            kayit = next((o for o in odunc if o["isbn"] == isbn), None)
            kitap = next((k for k in kitaplar if k["isbn"] == isbn), None)
            if not kayit or not kitap:
                yanit = {"ok": False, "mesaj": "Ödünç kaydı bulunamadı"}
            else:
                odunc.remove(kayit)
                kitap["adet"] += 1
                yaz(veri)
                yanit = {"ok": True, "mesaj": "İade alındı"}

        else:
            yanit = {"ok": False, "mesaj": "Bilinmeyen işlem"}

        sock.send_string(json.dumps(yanit, ensure_ascii=False))


if __name__ == "__main__":
    main()