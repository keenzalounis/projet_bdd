import pandas as pd  # lire, nettoyer et manipuler des fichiers CSV
import os            # Operating System (Créer un dossier, construire un chemin propre...)

# Crée le dossier clean si il n'existe pas
os.makedirs("data/clean", exist_ok=True)

# Liste des fichiers à traiter
files = [
    "Average-Temperature-of-Cities.csv",
    "cost-of-living.csv",
    "Tourist_Destinations.csv",
    "worldcities.csv",
    "Worldwide-Travel-Cities-Dataset.csv"
]

# Boucle sur chaque fichier pour le charger, nettoyer et sauvegarder
for file in files:
    path = f"data/raw/{file}"
    df = pd.read_csv(path)

    # Nettoyage générique
    df = df.drop_duplicates()           # Supprime les lignes dupliquées
    
    #df = df.dropna()  # Supprime les lignes avec au moins une valeur manquante

    # Nom du fichier clean
    clean_name = file.replace(".csv", "_clean.csv")
    
    # Sauvegarde du fichier nettoyé
    df.to_csv(f"data/clean/{clean_name}", index=False)
    print(f"✅ {clean_name} créé")


# -------------------------------
# Nettoyage spécifique pour worldcities.csv
# -------------------------------

df_cities = pd.read_csv('data/raw/worldcities.csv')

# On ne garde que les colonnes utiles
df_cities = df_cities[['city', 'country', 'iso2', 'lat', 'lng', 'population']]
df_cities = df_cities.drop_duplicates()
df_cities = df_cities.dropna(subset=['city', 'country'])  # On ne supprime pas si population manquante



# Sauvegarde du CSV clean spécifique
df_cities.to_csv("data/clean/worldcities_clean.csv", index=False)
print("✅ worldcities_clean.csv créé")


