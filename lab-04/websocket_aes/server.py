from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad
import tornado.ioloop
import tornado.web
import tornado.websocket

AES_KEY = get_random_bytes(16)


def encrypt_aes(key, message):
    cipher = AES.new(key, AES.MODE_CBC)
    ciphertext = cipher.encrypt(pad(message.encode('utf-8'), AES.block_size))
    return (cipher.iv + ciphertext).hex()


class WebSocketAESServer(tornado.websocket.WebSocketHandler):
    clients = set()

    def open(self):
        WebSocketAESServer.clients.add(self)
        print("Client connected.")

    def on_message(self, message):
        print(f"Received from client: {message}")
        encrypted_hex = encrypt_aes(AES_KEY, message)
        print(f"Encrypted (AES): {encrypted_hex}")
        self.write_message(encrypted_hex)

    def on_close(self):
        if self in WebSocketAESServer.clients:
            WebSocketAESServer.clients.remove(self)
        print("Client disconnected.")


def main():
    app = tornado.web.Application(
        [(r"/websocket/", WebSocketAESServer)],
        websocket_ping_interval=10,
        websocket_ping_timeout=30,
    )
    app.listen(8888)
    print(f"WebSocket AES Server listening on ws://localhost:8888/websocket/")
    print(f"AES Key (hex): {AES_KEY.hex()}")
    tornado.ioloop.IOLoop.current().start()


if __name__ == "__main__":
    main()
