import zmq

context = zmq.Context()
socket = context.socket(zmq.REP)
socket.bind("tcp://*:5555")

# Kitap listesi: kitap adi -> musait mi (True/False)
kitaplar = {
    "Suç ve Ceza": True,
    "1984": True,
    "Simyacı": False,
}

print("Kütüphane sunucusu 5555 portunda çalışıyor...")

while True:
    mesaj = socket.recv_string()
    print("Gelen istek:", mesaj)

    parcalar = mesaj.split("|")
    islem = parcalar[0]

    if islem == "LISTELE":
        satirlar = []
        for ad, musait in kitaplar.items():
            durum = "Müsait" if musait else "Ödünçte"
            satirlar.append(f"- {ad} ({durum})")
        cevap = "\n".join(satirlar)

    elif islem == "ODUNC_AL":
        kitap_adi = parcalar[1]
        if kitap_adi not in kitaplar:
            cevap = f"'{kitap_adi}' kütüphanede bulunamadı."
        elif not kitaplar[kitap_adi]:
            cevap = f"'{kitap_adi}' şu an ödünçte."
        else:
            kitaplar[kitap_adi] = False
            cevap = f"'{kitap_adi}' ödünç verildi."

    elif islem == "IADE_ET":
        kitap_adi = parcalar[1]
        if kitap_adi not in kitaplar:
            cevap = f"'{kitap_adi}' kütüphanede bulunamadı."
        elif kitaplar[kitap_adi]:
            cevap = f"'{kitap_adi}' zaten kütüphanede müsait."
        else:
            kitaplar[kitap_adi] = True
            cevap = f"'{kitap_adi}' iade alındı."

    else:
        cevap = "Bilinmeyen işlem."

    socket.send_string(cevap)