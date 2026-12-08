"""
Challenge SQLi — Blind Boolean-Based.
VOLONTAIREMENT VULNÉRABLE : ne jamais déployer tel quel sur un service exposé à Internet.

Contrairement au challenge "boutique" (in-band), celui-ci ne renvoie JAMAIS d'erreur SQL
ni de contenu réfléchi : seulement 2 états possibles ("Disponible" / "Indisponible").
C'est volontaire — c'est exactement la définition d'un oracle booléen.
"""
import os
import sqlite3
from flask import Flask, request, render_template_string, g

app = Flask(__name__)
DB_PATH = "/tmp/configurateur.db"
FLAG = os.environ.get("FLAG", "CTF{bo0l34n_or4cl3_on3_b1t_4t_4_t1m3}")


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
    conn.execute("INSERT INTO secrets VALUES (1, 'flag', ?)", (FLAG,))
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
        # VULNERABLE: concatenation directe dans la requete SQL.
        # Toute exception est volontairement avalee : le visiteur ne voit JAMAIS
        # de message d'erreur, uniquement "Disponible" ou "Indisponible" -> oracle booleen pur.
        query = "SELECT available FROM stock WHERE sku = '%s' LIMIT 1" % sku
        try:
            row = db.execute(query).fetchone()
            status = "Disponible" if row and row[0] == 1 else "Indisponible"
        except sqlite3.Error:
            status = "Indisponible"
    return render_template_string(PAGE, sku=sku, status=status)


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
