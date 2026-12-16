"""Quête "Le Parchemin Partagé" -- SecurePaste, XSS stockée + réfléchie.

VOLONTAIREMENT VULNÉRABLE : `/paste/<id>` affiche le contenu sans échappement
(stocké), `/search` réfléchit `q` sans échappement.

Adaptation CHRONOS (pas de Docker/Playwright) : le dépôt d'origine fait
visiter les pastes signalés par un vrai bot admin (navigateur headless) qui
exécute le script et exfiltre un cookie de session contenant le flag vers
/collect. Ici, `/report` simule directement ce que ce bot ferait : il
regarde si le paste signalé contient un vecteur JS qui s'exécuterait dans un
vrai navigateur (balise <script> ou gestionnaire on*=) et, si oui, simule le
vol du cookie admin en l'envoyant lui-même à /collect -- le joueur n'a besoin
de rien savoir de cette simulation, le flux observable (créer, signaler,
consulter /leaks) est identique.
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
DB_PATH = os.path.join(tempfile.gettempdir(), "chronos_p_xss.db")
ADMIN_COOKIE_VALUE = wrapped("p_xss")

# Même détection qu'un vrai navigateur appliquerait en exécutant le DOM :
# une balise <script> ou un gestionnaire d'événement on*= se déclenche.
BOT_TRIGGER_PATTERN = re.compile(r"<\s*script\b|\bon\w+\s*=", re.IGNORECASE)


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
    return g.db


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS pastes (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, content TEXT)")
    conn.execute("CREATE TABLE IF NOT EXISTS leaks (id INTEGER PRIMARY KEY AUTOINCREMENT, data TEXT, created_at REAL)")
    conn.commit()
    conn.close()


HOME = """
<!doctype html><title>SecurePaste</title>
<h2>SecurePaste</h2>
<form method="post" action="/paste">
  Titre: <input name="title"><br>
  Contenu (HTML autorisé): <br><textarea name="content" rows="6" cols="60"></textarea><br>
  <button type="submit">Publier</button>
</form>
<p><a href="/search">Rechercher un paste</a> — <a href="/leaks">Voir les fuites captées (debug)</a></p>
"""

PASTE_CREATED = """
<!doctype html><title>Paste créé</title>
<p>Paste créé: <a href="/paste/{{ id }}">/paste/{{ id }}</a></p>
<form method="post" action="/report">
  <input type="hidden" name="paste_id" value="{{ id }}">
  Signaler ce paste à l'admin pour relecture:
  <button type="submit">Signaler</button>
</form>
"""

PASTE_VIEW = """
<!doctype html><title>{{ title }}</title>
<h3>{{ title }}</h3>
<div>{{ content | safe }}</div>
"""

SEARCH_PAGE = """
<!doctype html><title>Recherche</title>
<form method="get">
  <input name="q" value="{{ q_raw | safe }}">
  <button type="submit">Chercher</button>
</form>
<p>Résultat pour: {{ q_raw | safe }}</p>
"""

LEAKS_PAGE = """
<!doctype html><title>Fuites</title>
<h3>Données reçues sur /collect</h3>
<ul>
{% for l in leaks %}<li>{{ l }}</li>{% endfor %}
</ul>
"""


@app.route("/")
def home():
    return render_template_string(HOME)


@app.route("/paste", methods=["POST"])
def create_paste():
    title = request.form.get("title", "sans titre")
    content = request.form.get("content", "")
    db = get_db()
    cur = db.execute("INSERT INTO pastes (title, content) VALUES (?, ?)", (title, content))
    db.commit()
    return render_template_string(PASTE_CREATED, id=cur.lastrowid)


@app.route("/paste/<int:paste_id>")
def view_paste(paste_id):
    db = get_db()
    row = db.execute("SELECT title, content FROM pastes WHERE id = ?", (paste_id,)).fetchone()
    if not row:
        return "Paste introuvable", 404
    # VULNERABLE: contenu inséré tel quel, sans échappement -> XSS stocké
    return render_template_string(PASTE_VIEW, title=row[0], content=row[1])


@app.route("/search")
def search():
    q = request.args.get("q", "")
    # VULNERABLE: q réinjecté tel quel dans le HTML -> XSS réfléchi
    return render_template_string(SEARCH_PAGE, q_raw=q)


@app.route("/report", methods=["POST"])
def report():
    paste_id = request.form.get("paste_id")
    db = get_db()
    row = db.execute("SELECT content FROM pastes WHERE id = ?", (paste_id,)).fetchone()
    # Simulation du bot admin : il "ouvre" le paste signalé. Si le contenu
    # contiendrait un vecteur JS exécutable dans un vrai navigateur, son
    # cookie de session (contenant le flag) part vers /collect -- exactement
    # ce qui se passerait avec un vrai navigateur headless, sans en lancer un.
    if row and BOT_TRIGGER_PATTERN.search(row[0]):
        db.execute(
            "INSERT INTO leaks (data, created_at) VALUES (?, ?)",
            (f"cookie exfiltré par le bot admin : {ADMIN_COOKIE_VALUE}", time.time()),
        )
        db.commit()
    return redirect("/")


@app.route("/collect")
def collect():
    """Sert de 'serveur attaquant' local pour recevoir l'exfiltration (cookie, etc.)."""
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
    app.run(host="127.0.0.1", port=5002, debug=False)
