import sys
import sqlite3
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QApplication
)
from PySide6.QtCore import Qt
from travel_gui import TravelApp

DB_PATH = "database.db"

class LoginApp(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("🔑 Connexion")
        self.resize(350, 450)
        
        self.setStyleSheet("""
            QWidget { background-color: #f5f6fa; font-family: Arial; }
            QLabel { font-size: 14px; color: #2f3640; }
            QLineEdit { 
                padding: 10px; 
                border: 1px solid #dcdde1; 
                border-radius: 5px; 
                background: white; 
            }
            QPushButton { 
                background-color: #3498db; 
                color: white; 
                font-weight: bold; 
                padding: 12px; 
                border-radius: 5px; 
                margin-top: 10px;
            }
            QPushButton:hover { background-color: #2980b9; }
        """)

        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(40, 40, 40, 40)

        # Titre
        title = QLabel("Connexion")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50; margin-bottom: 20px;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # Champs de saisie
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Nom d'utilisateur")
        layout.addWidget(QLabel("Nom d'utilisateur"))
        layout.addWidget(self.username_input)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Mot de passe")
        self.password_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(QLabel("Mot de passe"))
        layout.addWidget(self.password_input)

        # Bouton de connexion
        login_btn = QPushButton("SE CONNECTER")
        login_btn.setCursor(Qt.PointingHandCursor)
        login_btn.clicked.connect(self.attempt_login)
        layout.addWidget(login_btn)

        self.setLayout(layout)

    def attempt_login(self):
        username = self.username_input.text()
        password = self.password_input.text()

        if not username or not password:
            QMessageBox.warning(self, "Erreur", "Veuillez remplir tous les champs.")
            return

        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
            user_record = cursor.fetchone()
            conn.close()

            if user_record:
                # Ouvre l'application principale en passant le nom de l'utilisateur
                self.main_window = TravelApp(username=username)
                self.main_window.show()
                self.close() # Ferme la fenêtre de connexion
            else:
                QMessageBox.warning(self, "Échec", "Nom d'utilisateur ou mot de passe incorrect.")

        except sqlite3.Error as e:
            QMessageBox.critical(self, "Erreur DB", f"Erreur de base de données : {e}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = LoginApp()
    window.show()
    sys.exit(app.exec())
