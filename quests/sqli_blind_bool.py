"""Quête "Le Forgeron Silencieux" -- SQLi blind boolean-based.

VOLONTAIREMENT VULNÉRABLE : ne renvoie jamais d'erreur ni de contenu réfléchi,
seulement "Disponible" / "Indisponible" -- un oracle booléen pur.
"""

import os
import sqlite3
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flask import Flask, g, render_template_string, request  # noqa: E402

from challenges_data import wrapped  # noqa: E402

app = Flask(__name__)
DB_PATH = os.path.join(tempfile.gettempdir(), "chronos_p_sqli_bb.db")


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
    return g.db


def init_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE stock (sku TEXT PRIMARY KEY, label TEXT, available INTEGER)")
    conn.execute("CREATE TABLE secrets (id INTEGER PRIMARY KEY, label TEXT, value TEXT)")
    conn.execute("INSERT INTO stock VALUES ('A100', 'Carte graphique', 1)")
    conn.execute("INSERT INTO stock VALUES ('B200', 'Processeur', 0)")
    conn.execute("INSERT INTO stock VALUES ('C300', 'Carte mere', 1)")
    conn.execute("INSERT INTO secrets VALUES (1, 'flag', ?)", (wrapped("p_sqli_bb"),))
    conn.commit()
    conn.close()


PAGE = """
<!doctype html><title>Le Configurateur - Disponibilite</title>
<h2>Verifier la disponibilite d'une piece</h2>
<form method="get">
  Reference (SKU) : <input name="sku" value="{{ sku }}">
  <button type="submit">Verifier</button>
</form>
{% if status %}<p><strong>{{ status }}</strong></p>{% endif %}
<p style="color:#888">References connues a titre d'exemple : A100, B200, C300.</p>
"""


@app.route("/")
def check():
    sku = request.args.get("sku", "")
    status = None
    if sku:
        db = get_db()
        # VULNERABLE: concatenation directe. Toute exception est avalee : seul
        # Disponible/Indisponible fuite -> oracle booleen pur.
        query = "SELECT available FROM stock WHERE sku = '%s' LIMIT 1" % sku
        try:
            row = db.execute(query).fetchone()
            status = "Disponible" if row and row[0] == 1 else "Indisponible"
        except sqlite3.Error:
            status = "Indisponible"
    return render_template_string(PAGE, sku=sku, status=status)


init_db()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5009, debug=False)
