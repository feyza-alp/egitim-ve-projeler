import sys
import zmq
from PyQt5.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QTextEdit,
    QLabel,
)


class KutuphaneArayuzu(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Kütüphane Sistemi")
        self.resize(420, 320)

        # ZeroMQ istemci soketi (REQ)
        self.context = zmq.Context()
        self.socket = self.context.socket(zmq.REQ)
        self.socket.connect("tcp://localhost:5555")

        # Arayüz elemanları
        self.kitap_giris = QLineEdit()
        self.kitap_giris.setPlaceholderText("Kitap adını yazın (örnek: 1984)")

        self.listele_buton = QPushButton("Kitapları Listele")
        self.odunc_buton = QPushButton("Ödünç Al")
        self.iade_buton = QPushButton("İade Et")

        self.sonuc_alani = QTextEdit()
        self.sonuc_alani.setReadOnly(True)

        # Yerleşim düzeni
        ana_duzen = QVBoxLayout()
        ana_duzen.addWidget(QLabel("Kitap Adı:"))
        ana_duzen.addWidget(self.kitap_giris)

        buton_duzeni = QHBoxLayout()
        buton_duzeni.addWidget(self.listele_buton)
        buton_duzeni.addWidget(self.odunc_buton)
        buton_duzeni.addWidget(self.iade_buton)
        ana_duzen.addLayout(buton_duzeni)

        ana_duzen.addWidget(QLabel("Sunucu Yanıtı:"))
        ana_duzen.addWidget(self.sonuc_alani)

        self.setLayout(ana_duzen)

        # Butonlara tıklanınca çalışacak fonksiyonlar
        self.listele_buton.clicked.connect(self.kitaplari_listele)
        self.odunc_buton.clicked.connect(self.odunc_al)
        self.iade_buton.clicked.connect(self.iade_et)

    def istek_gonder(self, mesaj):
        self.socket.send_string(mesaj)
        cevap = self.socket.recv_string()
        self.sonuc_alani.setPlainText(cevap)

    def kitaplari_listele(self):
        self.istek_gonder("LISTELE")

    def odunc_al(self):
        kitap = self.kitap_giris.text().strip()
        if not kitap:
            self.sonuc_alani.setPlainText("Lütfen önce bir kitap adı girin.")
            return
        self.istek_gonder(f"ODUNC_AL|{kitap}")

    def iade_et(self):
        kitap = self.kitap_giris.text().strip()
        if not kitap:
            self.sonuc_alani.setPlainText("Lütfen önce bir kitap adı girin.")
            return
        self.istek_gonder(f"IADE_ET|{kitap}")


if __name__ == "__main__":
    uygulama = QApplication(sys.argv)
    pencere = KutuphaneArayuzu()
    pencere.show()
    sys.exit(uygulama.exec_())