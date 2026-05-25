import sys
import sqlite3
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox, QComboBox
from PySide6.QtCore import Qt

DB_PATH = "database.db"

class RegistrationApp(QWidget):
    def __init__(self):
        super().__init__()
        self.init_db()
        self.init_ui()

    def init_db(self):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                password TEXT,
                university TEXT,
                preferred_style TEXT
            )
        """)
        conn.commit()
        conn.close()

    def init_ui(self):
        self.setWindowTitle("📝 Inscription")
        self.resize(350, 450)
        layout = QVBoxLayout()

        self.username = QLineEdit()
        self.username.setPlaceholderText("Nom d'utilisateur")
        
        self.password = QLineEdit()
        self.password.setPlaceholderText("Mot de passe")
        self.password.setEchoMode(QLineEdit.Password)

        self.univ = QLineEdit()
        self.univ.setPlaceholderText("Université")

        self.style = QComboBox()
        self.style.addItems(["Adventure", "Beach", "Nature", "City", "Historical"])

        btn = QPushButton("CRÉER MON PROFIL")
        btn.clicked.connect(self.register_user)

        layout.addWidget(QLabel("Nom d'utilisateur :"))
        layout.addWidget(self.username)
        layout.addWidget(QLabel("Mot de passe :"))
        layout.addWidget(self.password)
        layout.addWidget(QLabel("Université :"))
        layout.addWidget(self.univ)
        layout.addWidget(QLabel("Style préféré :"))
        layout.addWidget(self.style)
        layout.addWidget(btn)
        self.setLayout(layout)

    def register_user(self):
        u, p, un, s = self.username.text(), self.password.text(), self.univ.text(), self.style.currentText()
        if u and p:
            try:
                conn = sqlite3.connect(DB_PATH)
                cursor = conn.cursor()
                cursor.execute("INSERT INTO users (username, password, university, preferred_style) VALUES (?,?,?,?)", (u,p,un,s))
                conn.commit()
                conn.close()
                QMessageBox.information(self, "Succès", "Compte créé ! Connectez-vous maintenant.")
                self.close()
            except:
                QMessageBox.warning(self, "Erreur", "Ce nom d'utilisateur existe déjà.")
