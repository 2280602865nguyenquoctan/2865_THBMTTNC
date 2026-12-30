import importlib.util
import os
import sys
from PyQt5.QtWidgets import QApplication, QMainWindow
from ui.hash_ui import Ui_MainWindow
from md5_hash import md5
from md5_library import calculate_md5
from blake2 import blake2


def load_module(filename, module_name):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sha256_mod = load_module("sha-256.py", "sha256_mod")
sha3_mod = load_module("sha-3.py", "sha3_mod")


class MyApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.ui.btn_hash.clicked.connect(self.compute_hashes)

    def compute_hashes(self):
        text = self.ui.txt_input.toPlainText()
        data_bytes = text.encode("utf-8")

        self.ui.txt_md5_custom.setText(md5(data_bytes))
        self.ui.txt_md5_lib.setText(calculate_md5(text))
        self.ui.txt_sha256.setText(sha256_mod.calculate_sha256_hash(text))
        self.ui.txt_sha3.setText(sha3_mod.sha3(data_bytes).hex())
        self.ui.txt_blake2.setText(blake2(data_bytes).hex())


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyApp()
    window.show()
    sys.exit(app.exec_())
