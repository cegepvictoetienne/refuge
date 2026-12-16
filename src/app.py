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
        rows = conn.execute("SELECT id, nom FROM animaux").fetchall()
    return jsonify([dict(r) for r in rows])

if __name__ == '__main__':
    app.run(debug=True)