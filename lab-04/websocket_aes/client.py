import threading
import tornado.ioloop
import tornado.websocket


class WebSocketAESClient:
    def __init__(self, io_loop):
        self.connection = None
        self.io_loop = io_loop
        self.response_event = threading.Event()
        self.input_started = False

    def start(self):
        self.connect()

    def stop(self):
        if self.connection:
            self.connection.close()
        self.io_loop.stop()

    def connect(self):
        print("Connecting to server...")
        tornado.websocket.websocket_connect(
            url="ws://localhost:8888/websocket/",
            callback=self.on_connect,
            on_message_callback=self.on_message,
            ping_interval=10,
            ping_timeout=30,
        )

    def on_connect(self, future):
        try:
            self.connection = future.result()
            print("Connected to server.")
            if not self.input_started:
                self.input_started = True
                threading.Thread(target=self.input_loop, daemon=True).start()
        except Exception:
            print("Could not connect, retrying in 3 seconds...")
            self.io_loop.call_later(3, self.connect)

    def input_loop(self):
        while True:
            message = input("Enter message ('exit' to quit): ")
            if message == "exit":
                self.io_loop.add_callback(self.stop)
                break
            self.response_event.clear()
            self.io_loop.add_callback(self.send_message, message)
            self.response_event.wait(timeout=5)

    def send_message(self, message):
        if self.connection:
            self.connection.write_message(message)

    def on_message(self, message):
        if message is None:
            print("Disconnected from server.")
            self.response_event.set()
            self.io_loop.stop()
            return

        print(f"Encrypted result from server: {message}")
        self.response_event.set()


def main():
    io_loop = tornado.ioloop.IOLoop.current()
    client = WebSocketAESClient(io_loop)
    io_loop.add_callback(client.start)
    io_loop.start()


if __name__ == "__main__":
    main()
