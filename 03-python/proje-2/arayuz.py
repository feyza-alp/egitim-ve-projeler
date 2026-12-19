import json
import sys
import zmq
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QPushButton, QTextEdit, QMessageBox
)


class Kutuphane(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Kütüphane")
        self.resize(480, 400)

        self.ctx = zmq.Context()
        self.sock = self._yeni_soket()

        self.ad = QLineEdit(placeholderText="Kitap adı")
        self.yazar = QLineEdit(placeholderText="Yazar")
        self.isbn = QLineEdit(placeholderText="ISBN")
        self.adet = QLineEdit(placeholderText="Adet")
        self.kisi = QLineEdit(placeholderText="Kişi (ödünç için)")
        self.ara = QLineEdit(placeholderText="Ara (ad veya yazar)")
        self.ekran = QTextEdit(readOnly=True)

        duzen = QVBoxLayout(self)
        for w in (self.ad, self.yazar, self.isbn, self.adet, self.kisi, self.ara):
            duzen.addWidget(w)

        satir = QHBoxLayout()
        for metin, fn in [
            ("Listele", self.listele),
            ("Ara", self.ara_yap),
            ("Ekle", self.ekle),
            ("Ödünç Al", self.odunc_al),
            ("İade Et", self.iade_et),
        ]:
            btn = QPushButton(metin)
            btn.clicked.connect(fn)
            satir.addWidget(btn)

        duzen.addLayout(satir)
        duzen.addWidget(self.ekran)

    def _yeni_soket(self):
        s = self.ctx.socket(zmq.REQ)
        s.setsockopt(zmq.RCVTIMEO, 3000)
        s.setsockopt(zmq.LINGER, 0)
        s.connect("tcp://localhost:5555")
        return s

    def gonder(self, paket):
        try:
            self.sock.send_string(json.dumps(paket, ensure_ascii=False))
            ham = self.sock.recv_string()
        except zmq.Again:
            self.sock.close()
            self.sock = self._yeni_soket()
            QMessageBox.warning(self, "Bağlantı Hatası", "Sunucu yanıt vermedi (sunucu açık mı?).")
            return

        yanit = json.loads(ham)
        mesaj = yanit.get("mesaj", "")
        veri = yanit.get("veri")

        if isinstance(veri, list):
            if not veri:
                self.ekran.setPlainText(f"{mesaj}\nKayıt bulunamadı.")
            else:
                satirlar = [
                    f"- {k['ad']} — {k['yazar']} (ISBN: {k['isbn']}, Adet: {k['adet']})"
                    for k in veri
                ]
                self.ekran.setPlainText(f"{mesaj}\n\n" + "\n".join(satirlar))
        else:
            self.ekran.setPlainText(mesaj)

        if not yanit.get("ok"):
            QMessageBox.warning(self, "Uyarı", mesaj or "Hata")

            
    def listele(self):
        self.gonder({"islem": "LISTELE"})

    def ara_yap(self):
        self.gonder({"islem": "ARA", "ara": self.ara.text()})

    def ekle(self):
        self.gonder({
            "islem": "EKLE",
            "ad": self.ad.text(),
            "yazar": self.yazar.text(),
            "isbn": self.isbn.text(),
            "adet": self.adet.text() or 0,
        })

    def odunc_al(self):
        self.gonder({"islem": "ODUNC_AL", "isbn": self.isbn.text(), "kisi": self.kisi.text()})

    def iade_et(self):
        self.gonder({"islem": "IADE_ET", "isbn": self.isbn.text()})


if __name__ == "__main__":
    app = QApplication(sys.argv)
    p = Kutuphane()
    p.show()
    sys.exit(app.exec_())