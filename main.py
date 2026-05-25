import sys
from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton, QLabel
from PySide6.QtCore import Qt
from connexion import LoginApp
from inscription import RegistrationApp

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🌍 Travel App - Menu")
        self.resize(300, 250)
        self.setStyleSheet("""
            QWidget { background-color: #f5f6fa; }
            QPushButton { 
                background-color: #34495e; color: white; font-weight: bold; 
                padding: 15px; border-radius: 8px; font-size: 14px;
            }
            QPushButton:hover { background-color: #2c3e50; }
        """)

        layout = QVBoxLayout()
        layout.setSpacing(20)

        title = QLabel("Bienvenue")
        title.setStyleSheet("font-size: 22px; font-weight: bold; color: #2c3e50;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        self.btn_login = QPushButton("SE CONNECTER")
        self.btn_login.clicked.connect(self.open_login)
        layout.addWidget(self.btn_login)

        self.btn_register = QPushButton("S'INSCRIRE")
        self.btn_register.clicked.connect(self.open_register)
        layout.addWidget(self.btn_register)

        self.setLayout(layout)

    def open_login(self):
        self.login_window = LoginApp()
        self.login_window.show()
        self.close()

    def open_register(self):
        self.register_window = RegistrationApp()
        self.register_window.show()
        # On ne ferme pas le main ici pour permettre de revenir en arrière si besoin

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
