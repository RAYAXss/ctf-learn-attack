"""Quête "Le Conseil Sous Scellés" -- XSS stockée + CSP mal configurée (difficile).

Deux obstacles, volontairement imparfaits : (1) une liste noire filtre
"<script", "onerror", "onload", "javascript:" -- mais pas "onfocus" ; (2) une
CSP est présente mais contient 'unsafe-inline', qui l'annule pour le JS inline.

Adaptation CHRONOS : bot "conseiller" simulé, même principe que la quête
"Le Parchemin Partagé" -- voir xss.py. Le déclencheur ici est spécifiquement
`autofocus` + un gestionnaire on*= HORS de la liste noire (ex: onfocus),
puisque c'est justement le vecteur que ce poste fait découvrir.
"""

import os
import re
import sqlite3
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flask import Flask, g, redirect, render_template_string, request  # noqa: E402

from challenges_data import wrapped  # noqa: E402

app = Flask(__name__)
DB_PATH = os.path.join(tempfile.gettempdir(), "chronos_p_xss_hard.db")
CONSEILLER_COOKIE_VALUE = wrapped("p_xss_hard")

BLOCKLIST = ["<script", "onerror", "onload", "javascript:"]

CSP = (
    "default-src 'self'; "
    "script-src 'self' 'unsafe-inline'; "
    "object-src 'none'; "
    "base-uri 'none'"
)

# Le bot ne se déclenche que sur un vecteur "sans interaction humaine" (le cas
# réel d'un bot qui se contente d'ouvrir la page) : autofocus + un gestionnaire
# d'événement HORS liste noire.
BOT_TRIGGER_PATTERN = re.compile(r"autofocus", re.IGNORECASE)
EVENT_HANDLER_PATTERN = re.compile(r"\bon(?!error\b|load\b)\w+\s*=", re.IGNORECASE)

ROBOTS_TXT = "User-agent: *\nDisallow: /internal/\n"


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
    return g.db


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS petitions (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, content TEXT)")
    conn.execute("CREATE TABLE IF NOT EXISTS leaks (id INTEGER PRIMARY KEY AUTOINCREMENT, data TEXT, created_at REAL)")
    conn.commit()
    conn.close()


def is_allowed(content):
    lowered = content.lower()
    return not any(bad in lowered for bad in BLOCKLIST)


HOME = """
<!doctype html><title>Le Conseil Sous Scellés</title>
<h2>Déposer une pétition au Conseil</h2>
<form method="post" action="/petition">
  Titre : <input name="title"><br>
  Contenu (HTML limité) : <br><textarea name="content" rows="6" cols="60"></textarea><br>
  <button type="submit">Déposer</button>
</form>
<p><a href="/leaks">Fuites captées (debug)</a></p>
"""

PETITION_CREATED = """
<!doctype html><title>Pétition déposée</title>
<p>Pétition déposée : <a href="/petition/{{ id }}">/petition/{{ id }}</a></p>
<form method="post" action="/submit">
  <input type="hidden" name="petition_id" value="{{ id }}">
  Transmettre au Conseil pour lecture :
  <button type="submit">Transmettre</button>
</form>
"""

PETITION_VIEW = """
<!doctype html><title>{{ title }}</title>
<h3>{{ title }}</h3>
<div>{{ content | safe }}</div>
"""

LEAKS_PAGE = """
<!doctype html><title>Fuites</title>
<h3>Données reçues sur /collect</h3>
<ul>
{% for l in leaks %}<li>{{ l }}</li>{% endfor %}
</ul>
"""


@app.after_request
def add_csp(resp):
    resp.headers["Content-Security-Policy"] = CSP
    return resp


@app.route("/robots.txt")
def robots():
    return ROBOTS_TXT, 200, {"Content-Type": "text/plain"}


@app.route("/")
def home():
    return render_template_string(HOME)


@app.route("/petition", methods=["POST"])
def create_petition():
    title = request.form.get("title", "sans titre")
    content = request.form.get("content", "")
    if not is_allowed(content):
        return "Contenu refusé : motif interdit détecté par le filtre du Conseil.", 400
    db = get_db()
    cur = db.execute("INSERT INTO petitions (title, content) VALUES (?, ?)", (title, content))
    db.commit()
    return render_template_string(PETITION_CREATED, id=cur.lastrowid)


@app.route("/petition/<int:petition_id>")
def view_petition(petition_id):
    db = get_db()
    row = db.execute("SELECT title, content FROM petitions WHERE id = ?", (petition_id,)).fetchone()
    if not row:
        return "Pétition introuvable", 404
    # VULNERABLE: contenu (déjà passé par le filtre, imparfait) inséré sans échappement.
    return render_template_string(PETITION_VIEW, title=row[0], content=row[1])


@app.route("/submit", methods=["POST"])
def submit():
    petition_id = request.form.get("petition_id")
    db = get_db()
    row = db.execute("SELECT content FROM petitions WHERE id = ?", (petition_id,)).fetchone()
    # Simulation du bot "conseiller" : se déclenche seulement si le contenu
    # aurait pris le focus automatiquement ET déclenché un handler hors liste
    # noire -- exactement le vecteur onfocus+autofocus que ce poste fait trouver.
    if row and BOT_TRIGGER_PATTERN.search(row[0]) and EVENT_HANDLER_PATTERN.search(row[0]):
        db.execute(
            "INSERT INTO leaks (data, created_at) VALUES (?, ?)",
            (f"cookie exfiltré par le bot conseiller : {CONSEILLER_COOKIE_VALUE}", time.time()),
        )
        db.commit()
    return redirect("/")


@app.route("/collect")
def collect():
    data = request.args.get("c", "")
    db = get_db()
    db.execute("INSERT INTO leaks (data, created_at) VALUES (?, ?)", (data, time.time()))
    db.commit()
    return "", 204


@app.route("/leaks")
def leaks():
    db = get_db()
    rows = [r[0] for r in db.execute("SELECT data FROM leaks ORDER BY id DESC").fetchall()]
    return render_template_string(LEAKS_PAGE, leaks=rows)


init_db()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5015, debug=False)
