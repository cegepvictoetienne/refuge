import sqlite3
import uuid
import shutil
from pathlib import Path

src = Path("./photos")
dst = Path("../site/photos")
dst_db = Path("../site/app.db")

especes = ["Chien", "Chat"]

# (nom, espèce)
races = [
    ("Maine Coon", "Chat"),
    ("Orange", "Chat"),
    ("Highland Lynx", "Chat"),
    ("Golden Retriever", "Chien"),
    ("Écaille de Tortue", "Chat"),
    ("Domestique", "Chat"),
    ("Shitzu", "Chien"),
    ("Retriever de la Nouvelle Écosse", "Chien"),
    ("Husky", "Chien"),
    ("Labrador", "Chien"),
    ("Siamois", "Chat"),
    ("Bengal", "Chat"),
    ("Lynx", "Chat"),
    ("American Shorthair", "Chat"),
    ("Calico", "Chat"),
    ("Void", "Chat"),
    ("Beagle", "Chien"),
]

# (id, nom, race, année de naissance)
animaux = [
    ("1001", "Roger", "Maine Coon", 2025),
    ("1002", "Moumou", "Orange", 2018),
    ("1003", "Maurice", "Highland Lynx", 2024),
    ("1004", "Malaya", "Golden Retriever", 2021),
    ("1005", "Toutoune", "Écaille de Tortue", 2014),
    ("1006", "Kranky-Kranky", "Domestique", 2026),
    ("1007", "Gustave", "Shitzu", 2021),
    ("1008", "Blue", "Retriever de la Nouvelle Écosse", 2022),
    ("1009", "Abi", "Domestique", 2026),
    ("1010", "Guizmo", "Husky", 2016),
    ("1011", "Balthazar", "Domestique", 2024),
    ("1012", "Xena", "Labrador", 2016),
    ("1013", "Choco", "Husky", 2024),
    ("1014", "Bibitte", "Domestique", 2014),
    ("1015", "Stuart", "Domestique", 2020),
    ("1016", "Kevin", "Domestique", 2020),
    ("1017", "Léa", "Siamois", 2012),
    ("1018", "Mia", "Bengal", 2014),
    ("1019", "Moka", "Domestique", 2013),
    ("1020", "Caramel", "Domestique", 2018),
    ("1021", "Sunny", "Orange", 2025),
    ("1022", "Smoothie", "Lynx", 2024),
    ("1023", "Moon", "American Shorthair", 2023),
    ("1024", "Kira", "Calico", 2017),
    ("1025", "Minet", "Domestique", 2014),
    ("1026", "Luna", "Void", 2017),
    ("1027", "Charlie", "Beagle", 2015),
]

# (titre, durée, espèce)
activites = [
    ("Brosser le chat", 15, "Chat"),
    ("Jouer avec le chat", 30, "Chat"),
    ("Flatter le chat", 30, "Chat"),
    ("Tailler les griffes", 30, "Chat"),
    ("Prendre une marche", 60, "Chien"),
    ("Lancer la balle", 30, "Chien"),
    ("Laver le chien", 60, "Chien"),
    ("Tailler les griffes", 30, "Chien"),
]

def creerTables(conn):
    print("Création des tables...")
    conn.execute("DROP TABLE IF EXISTS activites")
    conn.execute("DROP TABLE IF EXISTS photos")
    conn.execute("DROP TABLE IF EXISTS animaux")
    conn.execute("DROP TABLE IF EXISTS races")
    conn.execute("DROP TABLE IF EXISTS especes")

    # Créer la table espèces  
    conn.execute("CREATE TABLE IF NOT EXISTS especes (id TEXT PRIMARY KEY, nom TEXT)")

    # Créer la table races  
    conn.execute("""CREATE TABLE IF NOT EXISTS races (
        id UUID PRIMARY KEY, 
        nom TEXT,
        espece TEXT,
        FOREIGN KEY (espece) REFERENCES especes(id)
                    ON DELETE CASCADE
                    ON UPDATE CASCADE
        )""")

    # Créer la table des animaux
    conn.execute("""
    CREATE TABLE IF NOT EXISTS animaux (
        id TEXT PRIMARY KEY, 
        nom TEXT, 
        race TEXT,
        annee_naissance INT,
        FOREIGN KEY (race) REFERENCES races(id)
                    ON DELETE CASCADE
                    ON UPDATE CASCADE
        )
        """)

    # Créer la table des photos des animaux
    conn.execute("""
    CREATE TABLE IF NOT EXISTS photos (
        id TEXT PRIMARY KEY, 
        chemin TEXT, 
        animal TEXT,
        FOREIGN KEY (animal) REFERENCES animaux(id)
                    ON DELETE CASCADE
                    ON UPDATE CASCADE
        )
        """)

    # Créer la table des activités
    conn.execute("""
        CREATE TABLE IF NOT EXISTS activites (
            id TEXT PRIMARY KEY, 
            titre TEXT, 
            duree INT,
            espece TEXT, 
            FOREIGN KEY (espece) REFERENCES especes(id)
                        ON DELETE CASCADE
                        ON UPDATE CASCADE
            )
            """)

def creerAnimal(conn, id, nom, race, annee_naissance):

    uid = str(uuid.uuid7())
    conn.execute("INSERT INTO animaux (id, nom, race, annee_naissance) VALUES (?, ?, ?, ?)", (str(uid), nom, race, annee_naissance))

    dst.mkdir(parents=True, exist_ok=True)

    for f in src.iterdir():           
        if not f.is_file():
            continue
        if id in f.name:
            new_id = uuid.uuid4()
            new_name = f"{new_id}{f.suffix}"
            conn.execute("INSERT INTO photos (id, chemin, animal) VALUES (?, ?, ?)", (str(new_id), new_name, str(uid)))
            shutil.copy2(f, dst / new_name)  


def main():
    conn = sqlite3.connect(dst_db, detect_types=sqlite3.PARSE_DECLTYPES)

    # Faire le ménage avant de commencer 
    if dst.exists():
        shutil.rmtree(dst) 

    # Créer les tables
    creerTables(conn)

    # Alimenter les espèces
    print("Alimenter les espèces...")
    ids_especes = {}
    for nom in especes:
        ids_especes[nom] = str(uuid.uuid7())
        conn.execute("INSERT INTO especes VALUES (?, ?)", (ids_especes[nom], nom))
    print(f'{len(ids_especes)} espèces créées')

    # Alimenter les races
    print("Alimenter les races...")
    ids_races = {}
    for nom, espece in races:
        ids_races[nom] = str(uuid.uuid7())
        conn.execute("INSERT INTO races (id, nom, espece) VALUES (?, ?, ?)", (ids_races[nom], nom, ids_especes[espece]))
    print(f'{len(ids_races)} races créées')

        # Alimenter les activités
    print("Alimenter les activités...")
    for titre, duree, espece in activites:
        conn.execute("INSERT INTO activites (id, titre, duree, espece) VALUES (?, ?, ?, ?)", (str(uuid.uuid7()), titre, duree, ids_especes[espece]))
    print(f'{len(activites)} activités créées')

    # Alimenter les animaux
    print("Alimenter les animaux...")
    for id, nom, race, annee_naissance in animaux:
        creerAnimal(conn, id, nom, ids_races[race], annee_naissance)
    print(f'{len(animaux)} animaux créés')

    conn.commit()
    conn.close()
    print("Terminé")

if (__name__ == '__main__'):
    main()
