"""Quête "L'Échoppe Bavarde" -- SQLi in-band (error-based et UNION-based).

VOLONTAIREMENT VULNÉRABLE : requêtes construites par concaténation/format de
chaînes, sans paramètres liés. N'écoute que sur 127.0.0.1.
"""

import os
import sqlite3
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flask import Flask, g, render_template_string, request  # noqa: E402

from challenges_data import wrapped  # noqa: E402

app = Flask(__name__)
DB_PATH = os.path.join(tempfile.gettempdir(), "chronos_p_sqli.db")


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
    return g.db


def init_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, password TEXT, role TEXT)")
    conn.execute("CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price REAL, description TEXT)")
    conn.execute("CREATE TABLE secrets (id INTEGER PRIMARY KEY, label TEXT, value TEXT)")
    conn.execute("INSERT INTO users VALUES (1,'admin','S3curePass!2026','admin')")
    conn.execute("INSERT INTO users VALUES (2,'bob','bobby123','user')")
    conn.execute("INSERT INTO products VALUES (1,'Casque gaming',59.9,'Casque filaire RGB')")
    conn.execute("INSERT INTO products VALUES (2,'Clavier mecanique',89.9,'Switches rouges')")
    conn.execute("INSERT INTO products VALUES (3,'Souris sans fil',39.9,'DPI reglable')")
    conn.execute("INSERT INTO secrets VALUES (1,'flag', ?)", (wrapped("p_sqli"),))
    conn.commit()
    conn.close()


LOGIN_PAGE = """
<!doctype html><title>Boutique - Connexion</title>
<h2>Connexion</h2>
<form method="post">
  Utilisateur: <input name="username"><br>
  Mot de passe: <input name="password" type="password"><br>
  <button type="submit">Se connecter</button>
</form>
{% if error %}<p style="color:red">{{ error }}</p>{% endif %}
{% if success %}<p style="color:green">{{ success }}</p>{% endif %}
<p><a href="/products">Voir le catalogue (recherche)</a></p>
"""

PRODUCTS_PAGE = """
<!doctype html><title>Boutique - Catalogue</title>
<h2>Catalogue</h2>
<form method="get">
  Recherche: <input name="search" value="{{ q }}">
  <button type="submit">Chercher</button>
</form>
<table border="1" cellpadding="6">
<tr><th>id</th><th>name</th><th>price</th><th>description</th></tr>
{% for row in rows %}
<tr>{% for c in row %}<td>{{ c }}</td>{% endfor %}</tr>
{% endfor %}
</table>
{% if error %}<p style="color:red">Erreur SQL: {{ error }}</p>{% endif %}
<p><a href="/">Connexion</a></p>
"""


@app.route("/", methods=["GET", "POST"])
def login():
    error = None
    success = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        # VULNERABLE: concatenation directe dans la requete (auth bypass / UNION possible)
        query = "SELECT id, username, role FROM users WHERE username = '%s' AND password = '%s'" % (username, password)
        db = get_db()
        try:
            cur = db.execute(query)
            row = cur.fetchone()
            if row:
                success = "Bienvenue %s (role=%s)" % (row[1], row[2])
                if row[2] == "admin":
                    success += " — flag: " + wrapped("p_sqli")
            else:
                error = "Identifiants invalides"
        except sqlite3.Error as e:
            error = str(e)
    return render_template_string(LOGIN_PAGE, error=error, success=success)


@app.route("/products")
def products():
    q = request.args.get("search", "")
    db = get_db()
    error = None
    rows = []
    # VULNERABLE: concatenation directe -> UNION-based / error-based / blind SQLi
    query = "SELECT id, name, price, description FROM products WHERE name LIKE '%%%s%%'" % q
    try:
        rows = db.execute(query).fetchall()
    except sqlite3.Error as e:
        error = str(e)
    return render_template_string(PRODUCTS_PAGE, rows=rows, q=q, error=error)


init_db()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=False)
