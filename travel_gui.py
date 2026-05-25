import sys
import sqlite3
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QComboBox,
    QStackedLayout, QScrollArea, QGridLayout, QInputDialog
)
from PySide6.QtCore import Qt

import subprocess
import sys
import os
from PySide6.QtGui import QPixmap


DB_PATH = "database.db"

class TravelApp(QWidget):
    def __init__(self, username="Utilisateur"): # ajouter Argument username
        super().__init__()
        self.current_user = username # Stockage du nom de l'utilisateur
        
        

        self.setWindowTitle("🌍 Travel Recommendation System")
        self.resize(900, 600)
        
        
        
        
        self.limit = 30
        self.offset = 0
        self.last_query = ""
        self.last_params = []


        self.conn = sqlite3.connect(DB_PATH)
        self.cursor = self.conn.cursor()

        self.selected_rating = 0

        self.create_tables()
        
        self.user_id = self.get_or_create_user(username)
        self.init_ui()

    # UI
    def init_ui(self):
        main_layout = QVBoxLayout()

        #HEADER
        header = QHBoxLayout()
        
        mood_btn = QPushButton("🎭 Quelle est votre humeur ?")
        mood_btn.setStyleSheet("""
            background-color: #9b59b6; 
            color: white; 
            font-weight: bold; 
            border-radius: 5px; 
            padding: 5px 10px;
        """)
        mood_btn.clicked.connect(self.show_mood_selector)
        header.addWidget(mood_btn)
        
        
        fav_btn = QPushButton("⭐ Favoris")
        fav_btn.clicked.connect(self.show_favorites)

        history_btn = QPushButton("🕘 Historique")
        history_btn.clicked.connect(self.show_history)

        header.addWidget(fav_btn)
        header.addWidget(history_btn)

        
        
        header.addStretch()

        profile_btn = QPushButton("👤 Profil")
        profile_btn.clicked.connect(self.show_profile)
        header.addWidget(profile_btn)

        main_layout.addLayout(header)

        #Pages
        self.pages = QStackedLayout()

        self.search_page = self.create_search_page()
        self.profile_page = self.create_profile_page()
        self.detail_page = self.create_detail_page()

        self.pages.addWidget(self.search_page)
        self.pages.addWidget(self.profile_page)
        self.pages.addWidget(self.detail_page)

        main_layout.addLayout(self.pages)
        self.setLayout(main_layout)

    def create_detail_page(self):
        page = QWidget()
        self.detail_layout = QVBoxLayout()

        self.detail_title = QLabel()
        self.detail_title.setStyleSheet("font-size:22px;font-weight:bold;")

        self.detail_info = QLabel()
        self.detail_info.setWordWrap(True)
        self.detail_info.setStyleSheet("font-size:14px;")

        self.detail_description = QLabel()
        self.detail_description.setWordWrap(True)
        self.detail_description.setStyleSheet("""
            font-size: 14px;
            color: #333;
            margin-top: 10px;
            background: #f9f9f9;
            padding: 10px;
            border-radius: 5px;
        """)

        back_btn = QPushButton("⬅ Retour aux résultats")
        back_btn.clicked.connect(self.show_search)

        self.detail_layout.addWidget(self.detail_title)
        self.detail_layout.addWidget(self.detail_info)
        self.detail_layout.addWidget(self.detail_description)
        self.detail_layout.addStretch()
        self.detail_layout.addWidget(back_btn)

        page.setLayout(self.detail_layout)
        return page

    # ---------------- PAGE 1 : RECHERCHE ----------------
    def create_search_page(self):
        page = QWidget()
        layout = QVBoxLayout()

        # 🔍 Barre de recherche
        top_bar = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Rechercher une destination ou un pays...")
      

        filter_btn = QPushButton("⚙️ Filtres")
        filter_btn.clicked.connect(self.toggle_filters)

        top_bar.addWidget(self.search_input)
        top_bar.addWidget(filter_btn)
        layout.addLayout(top_bar)

        # 📦 Zone filtres (cachée)
        self.filters_widget = QWidget()
        filters_layout = QHBoxLayout()

        # ⭐ Étoiles
        stars_layout = QHBoxLayout()
        stars_layout.addWidget(QLabel("Note min :"))
        self.star_buttons = []
        for i in range(1, 6):
            btn = QPushButton("☆")
            btn.setFixedSize(32, 32)
            btn.setStyleSheet("font-size: 20px;")
            btn.clicked.connect(lambda _, r=i: self.set_rating(r))
            self.star_buttons.append(btn)
            stars_layout.addWidget(btn)

        self.budget_input = QLineEdit()
        self.budget_input.setPlaceholderText("Budget ($)")
        self.days_input = QLineEdit()
        self.days_input.setPlaceholderText("Nb jours")

        self.category_box = QComboBox()
        self.category_box.addItems(["Tous", "Beach", "City", "Historical", "Adventure", "Religious", "Nature"])
        
        self.activity_box = QComboBox()
        self.activity_box.addItems(["Toutes", "Surf", "Plongée", "Randonnée", "Escalade", "Musées", "Yoga"])

        self.season_box = QComboBox()
        self.season_box.addItems(["Toutes", "Summer", "Spring", "Autumn", "Winter"])

        filters_layout.addLayout(stars_layout)
        filters_layout.addWidget(self.budget_input)
        filters_layout.addWidget(self.days_input)
        filters_layout.addWidget(self.category_box)
        filters_layout.addWidget(self.activity_box)
        filters_layout.addWidget(self.season_box)

        self.filters_widget.setLayout(filters_layout)
        self.filters_widget.setVisible(False)
        layout.addWidget(self.filters_widget)

        # ----------- Buttons -----------
        buttons = QHBoxLayout()
        search_btn = QPushButton("🔍 Rechercher avec filtres")
        search_btn.clicked.connect(self.run_query)
        clear_btn = QPushButton("🧹 Réinitialiser")
        clear_btn.clicked.connect(self.clear_table)
        buttons.addWidget(search_btn)
        buttons.addWidget(clear_btn)
        layout.addLayout(buttons)

        # ----------- Scroll Area & Grid -----------
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.grid_container = QWidget()
        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(15)
        self.grid_container.setLayout(self.grid_layout)
        self.scroll.setWidget(self.grid_container)
        layout.addWidget(self.scroll)

        page.setLayout(layout)
        return page

    # ---------------- PAGE 2 : PROFIL ----------------
    def create_profile_page(self):
        page = QWidget()
        layout = QVBoxLayout()
        title = QLabel("👤 Profil utilisateur")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        layout.addWidget(title)
        
        # Affichage dynamique du nom passé au constructeur
        layout.addWidget(QLabel(f"Nom : {self.current_user}"))
        
        layout.addWidget(QLabel("Université : Sorbonne Paris Nord"))
        layout.addStretch()
        back_btn = QPushButton("⬅ Retour")
        back_btn.clicked.connect(self.show_search)
        layout.addWidget(back_btn)
        
        #Boutons profil
        btn_layout = QVBoxLayout()

        fav_btn = QPushButton("⭐ Favoris")
        fav_btn.clicked.connect(self.show_favorites)

        history_btn = QPushButton("🕘 Historique de recherche")
        history_btn.clicked.connect(self.show_history)

        settings_btn = QPushButton("⚙️ Paramètres")
        settings_btn.clicked.connect(self.show_settings)

        logout_btn = QPushButton("🚪 Déconnexion")
        logout_btn.setStyleSheet("color: red; font-weight: bold;")
        logout_btn.clicked.connect(self.logout)

        for btn in [fav_btn, history_btn, settings_btn, logout_btn]:
            btn.setFixedHeight(36)
            btn_layout.addWidget(btn)

        layout.addLayout(btn_layout)
        


        
        
        page.setLayout(layout)
        return page

    #Navigation & Actions
    def show_profile(self): self.pages.setCurrentIndex(1)
    def show_search(self): self.pages.setCurrentIndex(0)
    
    def toggle_filters(self):
        self.filters_widget.setVisible(not self.filters_widget.isVisible())

    def set_rating(self, rating):
        self.selected_rating = rating
        for i, btn in enumerate(self.star_buttons):
            btn.setText("★" if i < rating else "☆")
        self.run_query()

    # REQUÊTE ET RECHERCHE
    def run_query(self):
        self.offset = 0
        search_text = self.search_input.text().strip()

        query = "SELECT *, short_description FROM Worldwide_Travel_Cities_Dataset_clean,Tourist_Destinations_clean WHERE 1=1"
        params = []
        

    # Historique 
        if search_text:
            self.cursor.execute("""
                INSERT INTO search_history (user_id, search_text)
                VALUES (?, ?)
            """, (self.user_id, search_text))
            self.conn.commit()

            query += ' AND ("Destination Name" LIKE ? OR Country LIKE ?)'
            params.extend([f"%{search_text}%", f"%{search_text}%"])

        if self.selected_rating > 0:
            query += ' AND "Avg Rating" >= ?'
            params.append(self.selected_rating)

        if self.budget_input.text().isdigit() and self.days_input.text().isdigit():
            query += ' AND ("Avg Cost (USD/day)" * ?) <= ?'
            params.extend([
                int(self.days_input.text()),
                float(self.budget_input.text())
            ])

        if self.category_box.currentText() != "Tous":
            query += " AND Type = ?"
            params.append(self.category_box.currentText())

        if self.season_box.currentText() != "Toutes":
            query += ' AND "Best Season" = ?'
            params.append(self.season_box.currentText())
            
        query += " LIMIT 30"

        self.cursor.execute(query, params)
        rows = self.cursor.fetchall()
        columns = [desc[0] for desc in self.cursor.description]

        self.display_results(rows, columns)



    def display_results(self, rows, columns):
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        col_count = 3
        for i, data in enumerate(rows):
            info = dict(zip(columns, data))
            card = self.create_destination_card(info)
            self.grid_layout.addWidget(card, i // col_count, i % col_count)

    def create_destination_card(self, info):
        card = QWidget()
        card.setCursor(Qt.PointingHandCursor)
        card.setStyleSheet("""
            QWidget {
                background-color: #ffffff;
                border-radius: 10px;
                border: 1px solid #e0e0e0;
            }
            QWidget:hover { border: 1px solid #3498db; }
        """)
    
        layout = QVBoxLayout(card)

    # Image selon le pays
        img_label = QLabel()
        img_label.setFixedHeight(120)
        img_label.setAlignment(Qt.AlignCenter)

        country = info.get("Country", "unknown")
        image_path = os.path.join("images", f"{country}.jpg")  # chemin basé sur le pays
        if os.path.exists(image_path):
            pixmap = QPixmap(image_path).scaled(200, 120, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            img_label.setPixmap(pixmap)
        else:
            img_label.setText("📷 Image non disponible")
            img_label.setStyleSheet("color: #7f8c8d; font-size:12px;")

        layout.addWidget(img_label)

    # Nom, note et pays
        title = QLabel(info.get("Destination Name", "Inconnu"))
        title.setStyleSheet("font-weight: bold; font-size: 15px; border: none;color:black;")
    
        rating_val = int(float(info.get("Avg Rating", 0)))
        rating = QLabel("★" * rating_val)
        rating.setStyleSheet("color: #f1c40f; border: none;")
    
        country_label = QLabel(f"📍 {country}")
        country_label.setStyleSheet("color: #7f8c8d; border: none;")

        layout.addWidget(title)
        layout.addWidget(rating)
        layout.addWidget(country_label)
    
        card.mousePressEvent = lambda e, info=info: self.open_detail_page(info)
        return card

    def open_detail_page(self, info):
        dest_name = info.get("Destination Name", "")
        country = info.get("Country", "unknown")
        self.detail_title.setText(f"🌍 {dest_name}")


    # Créer nouvelle image
        self.detail_img_label = QLabel()
        self.detail_img_label.setAlignment(Qt.AlignCenter)
        self.detail_img_label.setFixedHeight(200)
        image_path = os.path.join("images", f"{country}.jpg")
        if os.path.exists(image_path):
            pixmap = QPixmap(image_path).scaled(400, 200, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.detail_img_label.setPixmap(pixmap)
        else:
            self.detail_img_label.setText("📷 Image non disponible")
            self.detail_img_label.setStyleSheet("color: #7f8c8d; font-size:12px;")

    # Insérer image après le titre
        self.detail_layout.insertWidget(1, self.detail_img_label)

    # Infos texte
        details = (
            f"📍 Nom : {dest_name}\n"
            f"🏷 Type : {info.get('Type','')}\n"
            f"⭐ Note : {info.get('Avg Rating','N/A')}/5\n"
            f"💰 Coût : {info.get('Avg Cost (USD/day)','N/A')} $/jour"
        )
        self.detail_info.setText(details)

    # Description courte
        short_desc = info.get("short_description", "Pas de description disponible pour cette destination.")
        self.detail_description.setText(short_desc)

    #Bouton Ajouter aux favoris
        if hasattr(self, 'fav_btn_detail') and self.fav_btn_detail:
            try:
                self.detail_layout.removeWidget(self.fav_btn_detail)
                self.fav_btn_detail.deleteLater()
            except RuntimeError:
                pass

        self.fav_btn_detail = QPushButton("⭐ Ajouter aux favoris")
        self.fav_btn_detail.setStyleSheet("""
            padding: 10px;
            background-color: #f1c40f;
            color: white;
            font-weight: bold;
            border-radius: 5px;
        """)
        self.fav_btn_detail.clicked.connect(lambda: self.add_favorite(info))
        self.detail_layout.insertWidget(self.detail_layout.count()-1, self.fav_btn_detail)

        self.pages.setCurrentIndex(2)





    def clear_table(self):
        self.search_input.clear()
        self.budget_input.clear()
        self.days_input.clear()
        self.category_box.setCurrentIndex(0)
        self.season_box.setCurrentIndex(0)
        self.set_rating(0)
        self.run_query()

    def create_tables(self):
        self.cursor.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE
        );

        CREATE TABLE IF NOT EXISTS favorites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            destination_name TEXT,
            country TEXT,
            added_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS search_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            search_text TEXT,
            searched_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        """)
        self.conn.commit()

    def show_mood_selector(self):
        moods = {
            "Aventurier (Besoin d'action)": "Adventure",
            "Fatigué (Besoin de repos)": "Beach",
            "Curieux (Histoire & Culture)": "Historical",
            "Spirituel (Zen & Calme)": "Religious",
            "Citadin (Shopping & Sorties)": "City",
            "Besoin d'air pur (Nature)": "Nature"
        }
        
        mood, ok = QInputDialog.getItem(self, "Votre humeur",
                                         "Comment vous sentez-vous aujourd'hui ?",
                                         list(moods.keys()), 0, False)
        
        if ok and mood:
            target_category = moods[mood]
            self.recommend_by_mood(target_category)

    def recommend_by_mood(self, category):
        self.search_input.clear()
        self.selected_rating = 0
        
        index = self.category_box.findText(category)
        if index >= 0:
            self.category_box.setCurrentIndex(index)
        
        query = "SELECT * FROM Tourist_Destinations_clean WHERE Type = ?"
        self.cursor.execute(query, (category,))
        rows = self.cursor.fetchall()
        columns = [desc[0] for desc in self.cursor.description]
        
        self.display_results(rows, columns)
        self.pages.setCurrentIndex(0)
        
        
        
    def load_results(self, clear=False):
        search_text = self.search_input.text()
        query = "SELECT * FROM Tourist_Destinations_clean WHERE 1=1"
        params = []

        if search_text:
            query += ' AND ("Destination Name" LIKE ? OR Country LIKE ?)'
            params.extend([f"%{search_text}%", f"%{search_text}%"])

        if self.selected_rating > 0:
            query += ' AND "Avg Rating" >= ?'
            params.append(self.selected_rating)

        if self.budget_input.text().isdigit() and self.days_input.text().isdigit():
            query += ' AND ("Avg Cost (USD/day)" * ?) <= ?'
            params.extend([int(self.days_input.text()), float(self.budget_input.text())])

        if self.category_box.currentText() != "Tous":
            query += " AND Type = ?"
            params.append(self.category_box.currentText())

        if self.season_box.currentText() != "Toutes":
            query += ' AND "Best Season" = ?'
            params.append(self.season_box.currentText())
                # Pagination
        query += " LIMIT ? OFFSET ?"
        params.extend([self.limit, self.offset])

    # Sauvegarde pour "voir plus"
        self.last_query = query
        self.last_params = params[:-2]

        self.cursor.execute(query, params)
        rows = self.cursor.fetchall()
        columns = [desc[0] for desc in self.cursor.description]

        if clear:
            self.clear_grid()

        self.display_results(rows, columns)
        self.add_see_more_button(len(rows))
            
            
    def clear_grid(self):
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
                
                
    def add_see_more_button(self, rows_count):
        if rows_count < self.limit:
            return  # plus rien à charger

        btn = QPushButton("➕ Voir plus")
        btn.setStyleSheet("""
            padding: 10px;
            font-weight: bold;
            background-color: #3498db;
            color: white;
            border-radius: 6px;
        """)
        btn.clicked.connect(self.load_more)

        row = self.grid_layout.rowCount()
        self.grid_layout.addWidget(btn, row, 0, 1, 3, Qt.AlignCenter)
        
        
    def load_more(self):
        self.offset += self.limit
        self.cursor.execute(
            self.last_query,
            self.last_params + [self.limit, self.offset]
        )
        rows = self.cursor.fetchall()
        columns = [desc[0] for desc in self.cursor.description]
        self.display_results(rows, columns)
        

    def show_settings(self):
        print("Paramètres cliqués")
    # plus tard : thème, langue, etc.

    def logout(self):
    # Chemin vers main.py
        main_path = os.path.join(os.path.dirname(__file__), "main.py")

    # Lancer main.py
        subprocess.Popen([sys.executable, main_path])

    # Fermer la fenêtre actuelle
        self.close()

        
        
        
    def get_or_create_user(self, username):
        self.cursor.execute(
            "SELECT id FROM users WHERE username = ?",
            (username,)
        )
        row = self.cursor.fetchone()
        if row:
            return row[0]

        self.cursor.execute(
            "INSERT INTO users (username) VALUES (?)",
            (username,)
        )
        self.conn.commit()
        return self.cursor.lastrowid
        
        
        
        
    def add_favorite(self, info):
        self.cursor.execute("""
            SELECT 1 FROM favorites
            WHERE user_id = ? AND destination_name = ?
            """, (self.user_id, info.get("Destination Name")))

        if self.cursor.fetchone():
            return  # déjà en favori

        self.cursor.execute("""
            INSERT INTO favorites (user_id, destination_name, country)
            VALUES (?, ?, ?)
        """, (
            self.user_id,
            info.get("Destination Name"),
            info.get("Country")
        ))
        self.conn.commit()
        
        
        
        
        
    def show_favorites(self):
    # Nettoyage de la page détail
        self.clear_detail_layout()

        self.detail_title.setText("⭐ Mes favoris")
        self.detail_info.setText("")

    # Créer un widget container pour les favoris
        container = QWidget()
        layout = QVBoxLayout(container)

    # Bouton supprimer tous
        clear_btn = QPushButton("🗑 Supprimer tous les favoris")
        clear_btn.setStyleSheet("color: red; font-weight: bold;")
        clear_btn.clicked.connect(self.clear_favorites)
        layout.addWidget(clear_btn)

        self.cursor.execute("""
            SELECT destination_name, country
            FROM favorites
            WHERE user_id = ?
            ORDER BY added_at DESC
        """, (self.user_id,))

        rows = self.cursor.fetchall()

        if not rows:
            layout.addWidget(QLabel("Aucun favori enregistré."))
        else:
            for name, country in rows:
                row_widget = QWidget()
                row_layout = QHBoxLayout(row_widget)

                label = QLabel(f"🌍 {name} ({country})")

                delete_btn = QPushButton("❌")
                delete_btn.setFixedWidth(40)
                delete_btn.clicked.connect(
                    lambda _, n=name: self.remove_favorite(n)
                )
 
                row_layout.addWidget(label)
                row_layout.addStretch()
                row_layout.addWidget(delete_btn)

                layout.addWidget(row_widget)

        self.detail_description.setText("")
        self.detail_layout.addWidget(container)
        self.pages.setCurrentIndex(2)


        
        
        
    def show_history(self):
        self.clear_detail_layout()
    
    # Créer un container scrollable
        container = QWidget()
        layout = QVBoxLayout(container)
    
    # Bouton supprimer tout
        clear_all_btn = QPushButton("🗑 Supprimer tout l'historique")
        clear_all_btn.setStyleSheet("color: red; font-weight: bold;")
        clear_all_btn.clicked.connect(self.clear_history)
        layout.addWidget(clear_all_btn)

    # Récupérer l'historique
        self.cursor.execute("""
            SELECT id, search_text
            FROM search_history
            WHERE user_id = ?
            ORDER BY searched_at DESC
            LIMIT 50
        """, (self.user_id,))
        rows = self.cursor.fetchall()

        if not rows:
            layout.addWidget(QLabel("Aucun historique de recherche."))
        else:
            for hist_id, text in rows:
                row_widget = QWidget()
                row_layout = QHBoxLayout(row_widget)

                label = QLabel(f"🕘 {text}")
                delete_btn = QPushButton("❌")
                delete_btn.setFixedWidth(40)
                delete_btn.clicked.connect(lambda _, hid=hist_id: self.remove_history(hid))

                row_layout.addWidget(label)
                row_layout.addStretch()
                row_layout.addWidget(delete_btn)

                layout.addWidget(row_widget)

        self.detail_title.setText("Historique")
        self.detail_info.setText("")
        self.detail_description.setText("")
    
        self.detail_layout.addWidget(container)
        self.pages.setCurrentIndex(2)

        
        
    def remove_favorite(self, destination_name):
        self.cursor.execute("""
            DELETE FROM favorites
            WHERE user_id = ? AND destination_name = ?
            """, (self.user_id, destination_name))
        self.conn.commit()

    # Rafraîchir la liste
        self.show_favorites()
        
        
        
    def clear_favorites(self):
        self.cursor.execute("""
            DELETE FROM favorites
            WHERE user_id = ?
        """, (self.user_id,))
        self.conn.commit()

        self.show_favorites()
        
        
        
    #nettoyer la page détail
    def clear_detail_layout(self):
    # Supprimer tous les widgets sauf ceux fixes
        for i in reversed(range(self.detail_layout.count())):
            widget = self.detail_layout.itemAt(i).widget()
            if widget and widget not in (self.detail_title, self.detail_info, self.detail_description):
                widget.deleteLater()
                
                
                
    def remove_history(self, hist_id):
        self.cursor.execute("DELETE FROM search_history WHERE id = ?", (hist_id,))
        self.conn.commit()
        self.show_history()  # refraichir la page
            
            
    def clear_history(self):
        self.cursor.execute("DELETE FROM search_history WHERE user_id = ?", (self.user_id,))
        self.conn.commit()
        self.show_history() # refraichir la page


















if __name__ == "__main__":
    app = QApplication(sys.argv)
    # Lancement avec un nom par défaut ou récupéré
    window = TravelApp(username="Yassine")
    window.show()
    sys.exit(app.exec())
