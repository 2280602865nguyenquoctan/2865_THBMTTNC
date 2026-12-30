import os
import sys
from cryptography.hazmat.primitives import serialization
from PyQt5.QtCore import QThread, pyqtSignal
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
from ui.dh_ui import Ui_MainWindow
from server import generate_dh_parameters, generate_server_key_pair
from client import generate_client_key_pair, derive_shared_secret

KEY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "server_public_key.pem")


class ServerKeyWorker(QThread):
    finished_signal = pyqtSignal(str)
    error_signal = pyqtSignal(str)

    def run(self):
        try:
            parameters = generate_dh_parameters()
            _private_key, public_key = generate_server_key_pair(parameters)
            pem_bytes = public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo,
            )
            with open(KEY_FILE, "wb") as f:
                f.write(pem_bytes)
            self.finished_signal.emit(pem_bytes.decode("utf-8"))
        except Exception as e:
            self.error_signal.emit(str(e))


class MyApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.worker = None

        self.ui.btn_gen_server.clicked.connect(self.generate_server_keys)
        self.ui.btn_gen_client.clicked.connect(self.derive_client_secret)

    def generate_server_keys(self):
        self.ui.btn_gen_server.setEnabled(False)
        self.ui.statusbar.showMessage("Generating DH parameters and server keys...")
        self.worker = ServerKeyWorker()
        self.worker.finished_signal.connect(self.on_server_keys_ready)
        self.worker.error_signal.connect(self.on_worker_error)
        self.worker.start()

    def on_server_keys_ready(self, pem_text):
        self.ui.btn_gen_server.setEnabled(True)
        self.ui.txt_server_pub.setText(pem_text)
        self.ui.statusbar.showMessage("Saved server_public_key.pem")
        QMessageBox.information(self, "Success", "Server keys generated successfully")

    def on_worker_error(self, err):
        self.ui.btn_gen_server.setEnabled(True)
        self.ui.statusbar.clearMessage()
        QMessageBox.warning(self, "Error", err)

    def derive_client_secret(self):
        if not os.path.exists(KEY_FILE):
            QMessageBox.warning(self, "Error", "server_public_key.pem not found. Generate Server Keys first.")
            return

        try:
            with open(KEY_FILE, "rb") as f:
                pem_bytes = f.read()
                server_public_key = serialization.load_pem_public_key(pem_bytes)

            self.ui.txt_server_pub.setText(pem_bytes.decode("utf-8"))

            parameters = server_public_key.parameters()
            private_key, public_key = generate_client_key_pair(parameters)
            client_pem = public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo,
            ).decode("utf-8")

            shared_secret = derive_shared_secret(private_key, server_public_key)

            self.ui.txt_client_pub.setText(client_pem)
            self.ui.txt_shared_secret.setText(shared_secret.hex())
            self.ui.statusbar.showMessage("Derived shared secret successfully")
            QMessageBox.information(self, "Success", "Derived Shared Secret Successfully")
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyApp()
    window.show()
    sys.exit(app.exec_())
