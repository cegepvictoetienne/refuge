from flask import Flask, jsonify, send_from_directory
import sqlite3
import uuid

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect("app.db")
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/api/animaux', methods=['GET'])
def lire_animaux():
    with get_db() as conn:
        animaux = conn.execute("""
            SELECT a.id, a.nom, a.annee_naissance, r.nom AS race, e.nom AS espece
            FROM animaux a
            LEFT JOIN races r ON r.id = a.race
            LEFT JOIN especes e ON e.id = r.espece
            ORDER BY a.rowid
        """).fetchall()
        photos = conn.execute("SELECT animal, chemin FROM photos ORDER BY rowid").fetchall()

    # Regrouper les photos par animal (servies par nginx sous /photos/)
    photos_par_animal = {}
    for p in photos:
        photos_par_animal.setdefault(p["animal"], []).append(f"/photos/{p['chemin']}")

    return jsonify([
        {**dict(a), "photos": photos_par_animal.get(a["id"], [])}
        for a in animaux
    ])

if __name__ == '__main__':
    app.run(debug=True)