"""
Challenge XSS Stockée + CSP (Difficile) — "Le Conseil Sous Scellés".

Deux obstacles, volontairement imparfaits tous les deux :

1. Une liste noire filtre "<script", "onerror", "onload" et "javascript:"
   à la PUBLICATION d'une pétition -> il faut un vecteur qu'elle ne couvre
   pas (ex: onfocus + autofocus, qui s'auto-déclenche sans interaction).
2. Un en-tête Content-Security-Policy est bien présent -- mais il contient
   'unsafe-inline' dans script-src, ce qui l'annule complètement pour du
   JS inline. Sa seule présence ne prouve rien : il faut vérifier CE QU'IL
   AUTORISE vraiment.

Un bot "conseiller" (service séparé, voir bot.py) relit les pétitions
transmises au conseil avec un cookie de session contenant le flag.
"""
import os
import sqlite3
import time
from flask import Flask, request, render_template_string, g, redirect

app = Flask(__name__)
DB_PATH = "/tmp/conseil.db"
FLAG = os.environ.get("FLAG", "CTF{csp_un54f3_1nl1n3_bl4ckl1st_byp4ss3d}")

BLOCKLIST = ["<script", "onerror", "onload", "javascript:"]

CSP = (
    "default-src 'self'; "
    "script-src 'self' 'unsafe-inline'; "
    "object-src 'none'; "
    "base-uri 'none'"
)

ROBOTS_TXT = """User-agent: *
Disallow: /internal/
"""


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
    return g.db


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS petitions (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, content TEXT)")
    conn.execute("CREATE TABLE IF NOT EXISTS submissions (id INTEGER PRIMARY KEY AUTOINCREMENT, petition_id INTEGER, status TEXT, created_at REAL)")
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
    db.execute("INSERT INTO submissions (petition_id, status, created_at) VALUES (?, 'pending', ?)", (petition_id, time.time()))
    db.commit()
    return redirect("/")


@app.route("/internal/submissions")
def internal_submissions():
    """Utilisé par le bot conseiller pour savoir quoi relire."""
    db = get_db()
    rows = db.execute("SELECT id, petition_id FROM submissions WHERE status = 'pending'").fetchall()
    return {"submissions": [{"id": r[0], "petition_id": r[1]} for r in rows]}


@app.route("/internal/submissions/<int:sub_id>/done", methods=["POST"])
def internal_submission_done(sub_id):
    db = get_db()
    db.execute("UPDATE submissions SET status = 'done' WHERE id = ?", (sub_id,))
    db.commit()
    return {"ok": True}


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


@app.route("/internal/conseiller-flag-cookie-value")
def conseiller_flag_cookie_value():
    """Valeur que le bot conseiller utilisera comme cookie de session (bot uniquement)."""
    return {"cookie_value": FLAG}


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
