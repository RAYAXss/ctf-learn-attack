"""
Challenge XSS — "SecurePaste", un pastebin volontairement vulnérable.
- /paste/<id> affiche le contenu SANS échappement -> XSS stocké.
- /search reflète `q` SANS échappement -> XSS réfléchi.
- Un bot "admin" (service séparé, voir bot.py) visite les pastes signalés
  avec un cookie contenant le flag, cookie non HttpOnly -> volable en JS.
- /collect fait office de "serveur attaquant" local pour récupérer
  l'exfiltration (en vrai, on utiliserait son propre serveur).
"""
import os
import sqlite3
import time
from flask import Flask, request, render_template_string, g, redirect

app = Flask(__name__)
DB_PATH = "/tmp/paste.db"
FLAG = os.environ.get("FLAG", "CTF{xss_c00k13_st34l1ng_w0rks}")


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
    return g.db


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS pastes (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, content TEXT)")
    conn.execute("CREATE TABLE IF NOT EXISTS reports (id INTEGER PRIMARY KEY AUTOINCREMENT, paste_id INTEGER, status TEXT, created_at REAL)")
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
    db.execute("INSERT INTO reports (paste_id, status, created_at) VALUES (?, 'pending', ?)", (paste_id, time.time()))
    db.commit()
    return redirect("/")


@app.route("/internal/reports")
def internal_reports():
    """Utilisé par le bot admin (service séparé) pour savoir quoi visiter."""
    db = get_db()
    rows = db.execute("SELECT id, paste_id FROM reports WHERE status = 'pending'").fetchall()
    return {"reports": [{"id": r[0], "paste_id": r[1]} for r in rows]}


@app.route("/internal/reports/<int:report_id>/done", methods=["POST"])
def internal_report_done(report_id):
    db = get_db()
    db.execute("UPDATE reports SET status = 'done' WHERE id = ?", (report_id,))
    db.commit()
    return {"ok": True}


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


@app.route("/internal/admin-flag-cookie-value")
def admin_flag_cookie_value():
    """Valeur que le bot admin utilisera comme cookie de session (pour le bot uniquement)."""
    return {"cookie_value": FLAG}


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
