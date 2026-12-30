import sys
import socket
import threading
from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad
from PyQt5.QtCore import pyqtSignal
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
from ui.aes_rsa_ui import Ui_MainWindow


def encrypt_message(key, message):
    cipher = AES.new(key, AES.MODE_CBC)
    ciphertext = cipher.encrypt(pad(message.encode(), AES.block_size))
    return cipher.iv + ciphertext


def decrypt_message(key, encrypted_message):
    iv = encrypted_message[:AES.block_size]
    ciphertext = encrypted_message[AES.block_size:]
    cipher = AES.new(key, AES.MODE_CBC, iv)
    decrypted_message = unpad(cipher.decrypt(ciphertext), AES.block_size)
    return decrypted_message.decode()


class MyApp(QMainWindow):
    log_signal = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.client_socket = None
        self.aes_key = None
        self.connected = False

        self.server_socket = None
        self.server_running = False
        self.server_clients = []
        self.server_key = None

        self.log_signal.connect(self.append_log)
        self.ui.btn_start_server.clicked.connect(self.start_server)
        self.ui.btn_connect.clicked.connect(self.connect_to_server)
        self.ui.btn_disconnect.clicked.connect(self.disconnect_from_server)
        self.ui.btn_send.clicked.connect(self.send_message)
        self.ui.txt_message.returnPressed.connect(self.send_message)

    def append_log(self, text):
        self.ui.txt_chat_log.append(text)

    def start_server(self):
        if self.server_running:
            QMessageBox.information(self, "Info", "Server is already running")
            return

        host = self.ui.txt_host.text().strip() or "localhost"
        try:
            port = int(self.ui.txt_port.text().strip())
        except ValueError:
            QMessageBox.warning(self, "Error", "Invalid port number")
            return

        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.bind((host, port))
            self.server_socket.listen(5)
            self.server_key = RSA.generate(2048)
            self.server_running = True
            self.ui.btn_start_server.setEnabled(False)
            self.log_signal.emit(f"[Server] Listening on {host}:{port}")
            threading.Thread(target=self.accept_clients, daemon=True).start()
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Cannot start server: {e}")

    def accept_clients(self):
        while self.server_running:
            try:
                client_sock, client_addr = self.server_socket.accept()
                threading.Thread(
                    target=self.handle_server_client,
                    args=(client_sock, client_addr),
                    daemon=True,
                ).start()
            except Exception:
                break

    def handle_server_client(self, client_sock, client_addr):
        self.log_signal.emit(f"[Server] Connected with {client_addr}")
        aes_key = None
        try:
            client_sock.send(self.server_key.publickey().export_key(format='PEM'))
            client_received_key = RSA.import_key(client_sock.recv(2048))

            aes_key = get_random_bytes(16)
            cipher_rsa = PKCS1_OAEP.new(client_received_key)
            encrypted_aes_key = cipher_rsa.encrypt(aes_key)
            client_sock.send(encrypted_aes_key)

            self.server_clients.append((client_sock, aes_key))

            while self.server_running:
                encrypted_message = client_sock.recv(1024)
                if not encrypted_message:
                    break
                decrypted_message = decrypt_message(aes_key, encrypted_message)
                self.log_signal.emit(f"[Server] Received from {client_addr}: {decrypted_message}")

                for client, key in list(self.server_clients):
                    if client != client_sock:
                        encrypted = encrypt_message(key, decrypted_message)
                        client.send(encrypted)

                if decrypted_message == "exit":
                    break
        except Exception:
            pass
        finally:
            if aes_key is not None and (client_sock, aes_key) in self.server_clients:
                self.server_clients.remove((client_sock, aes_key))
            client_sock.close()
            self.log_signal.emit(f"[Server] Connection with {client_addr} closed")

    def connect_to_server(self):
        if self.connected:
            QMessageBox.information(self, "Info", "Already connected")
            return

        host = self.ui.txt_host.text().strip() or "localhost"
        try:
            port = int(self.ui.txt_port.text().strip())
        except ValueError:
            QMessageBox.warning(self, "Error", "Invalid port number")
            return

        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((host, port))

            client_key = RSA.generate(2048)
            _server_public_key = RSA.import_key(self.client_socket.recv(2048))
            self.client_socket.send(client_key.publickey().export_key(format='PEM'))

            encrypted_aes_key = self.client_socket.recv(2048)
            cipher_rsa = PKCS1_OAEP.new(client_key)
            self.aes_key = cipher_rsa.decrypt(encrypted_aes_key)
            self.connected = True

            self.log_signal.emit(f"[Client] Connected to {host}:{port}")
            self.log_signal.emit(f"[Client] AES Key (hex): {self.aes_key.hex()}")

            threading.Thread(target=self.receive_messages, daemon=True).start()
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Cannot connect: {e}")

    def receive_messages(self):
        while self.connected:
            try:
                encrypted_message = self.client_socket.recv(1024)
                if not encrypted_message:
                    break
                decrypted_message = decrypt_message(self.aes_key, encrypted_message)
                self.log_signal.emit(f"Received: {decrypted_message}")
            except Exception:
                break
        self.connected = False

    def send_message(self):
        if not self.connected or not self.client_socket or not self.aes_key:
            QMessageBox.warning(self, "Warning", "Not connected to server")
            return

        message = self.ui.txt_message.text().strip()
        if not message:
            return

        try:
            encrypted_message = encrypt_message(self.aes_key, message)
            self.client_socket.send(encrypted_message)
            self.log_signal.emit(f"Me: {message}")
            self.ui.txt_message.clear()
            if message == "exit":
                self.disconnect_from_server(send_exit=False)
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Send failed: {e}")

    def disconnect_from_server(self, send_exit=True):
        if not self.connected:
            return
        try:
            if send_exit and self.client_socket and self.aes_key:
                self.client_socket.send(encrypt_message(self.aes_key, "exit"))
        except Exception:
            pass
        self.connected = False
        if self.client_socket:
            try:
                self.client_socket.close()
            except Exception:
                pass
            self.client_socket = None
        self.log_signal.emit("[Client] Disconnected")

    def closeEvent(self, event):
        self.disconnect_from_server()
        self.server_running = False
        if self.server_socket:
            try:
                self.server_socket.close()
            except Exception:
                pass
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyApp()
    window.show()
    sys.exit(app.exec_())
