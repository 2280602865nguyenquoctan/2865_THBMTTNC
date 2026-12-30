# -*- coding: utf-8 -*-

from PyQt5 import QtCore, QtGui, QtWidgets


class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        MainWindow.setObjectName("MainWindow")
        MainWindow.resize(640, 480)
        self.centralwidget = QtWidgets.QWidget(MainWindow)
        self.centralwidget.setObjectName("centralwidget")
        self.label = QtWidgets.QLabel(self.centralwidget)
        self.label.setGeometry(QtCore.QRect(140, 15, 361, 31))
        font = QtGui.QFont()
        font.setPointSize(16)
        font.setBold(True)
        font.setWeight(75)
        self.label.setFont(font)
        self.label.setAlignment(QtCore.Qt.AlignCenter)
        self.label.setObjectName("label")
        self.btn_gen_server = QtWidgets.QPushButton(self.centralwidget)
        self.btn_gen_server.setGeometry(QtCore.QRect(110, 60, 181, 30))
        self.btn_gen_server.setObjectName("btn_gen_server")
        self.btn_gen_client = QtWidgets.QPushButton(self.centralwidget)
        self.btn_gen_client.setGeometry(QtCore.QRect(350, 60, 181, 30))
        self.btn_gen_client.setObjectName("btn_gen_client")
        self.label_2 = QtWidgets.QLabel(self.centralwidget)
        self.label_2.setGeometry(QtCore.QRect(20, 105, 141, 21))
        self.label_2.setObjectName("label_2")
        self.txt_server_pub = QtWidgets.QTextEdit(self.centralwidget)
        self.txt_server_pub.setGeometry(QtCore.QRect(20, 130, 601, 95))
        self.txt_server_pub.setReadOnly(True)
        self.txt_server_pub.setObjectName("txt_server_pub")
        self.label_3 = QtWidgets.QLabel(self.centralwidget)
        self.label_3.setGeometry(QtCore.QRect(20, 235, 141, 21))
        self.label_3.setObjectName("label_3")
        self.txt_client_pub = QtWidgets.QTextEdit(self.centralwidget)
        self.txt_client_pub.setGeometry(QtCore.QRect(20, 260, 601, 85))
        self.txt_client_pub.setReadOnly(True)
        self.txt_client_pub.setObjectName("txt_client_pub")
        self.label_4 = QtWidgets.QLabel(self.centralwidget)
        self.label_4.setGeometry(QtCore.QRect(20, 355, 141, 21))
        self.label_4.setObjectName("label_4")
        self.txt_shared_secret = QtWidgets.QTextEdit(self.centralwidget)
        self.txt_shared_secret.setGeometry(QtCore.QRect(20, 380, 601, 65))
        self.txt_shared_secret.setReadOnly(True)
        self.txt_shared_secret.setObjectName("txt_shared_secret")
        MainWindow.setCentralWidget(self.centralwidget)
        self.menubar = QtWidgets.QMenuBar(MainWindow)
        self.menubar.setGeometry(QtCore.QRect(0, 0, 640, 26))
        self.menubar.setObjectName("menubar")
        MainWindow.setMenuBar(self.menubar)
        self.statusbar = QtWidgets.QStatusBar(MainWindow)
        self.statusbar.setObjectName("statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.retranslateUi(MainWindow)
        QtCore.QMetaObject.connectSlotsByName(MainWindow)

    def retranslateUi(self, MainWindow):
        _translate = QtCore.QCoreApplication.translate
        MainWindow.setWindowTitle(_translate("MainWindow", "Diffie-Hellman Key Pair"))
        self.label.setText(_translate("MainWindow", "DIFFIE-HELLMAN KEY PAIR"))
        self.btn_gen_server.setText(_translate("MainWindow", "Generate Server Keys"))
        self.btn_gen_client.setText(_translate("MainWindow", "Derive Shared Secret"))
        self.label_2.setText(_translate("MainWindow", "Server Public Key:"))
        self.label_3.setText(_translate("MainWindow", "Client Public Key:"))
        self.label_4.setText(_translate("MainWindow", "Shared Secret (Hex):"))


if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)
    MainWindow = QtWidgets.QMainWindow()
    ui = Ui_MainWindow()
    ui.setupUi(MainWindow)
    MainWindow.show()
    sys.exit(app.exec_())
