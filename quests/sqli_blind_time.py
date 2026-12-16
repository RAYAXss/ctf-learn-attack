"""Quête "Le Sablier de l'Alchimiste" -- SQLi blind time-based.

VOLONTAIREMENT VULNÉRABLE : la réponse HTTP est toujours identique ; seul le
délai de réponse fuit de l'information.
"""

import os
import sqlite3
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flask import Flask, g, render_template_string, request  # noqa: E402

from challenges_data import wrapped  # noqa: E402

app = Flask(__name__)
DB_PATH = os.path.join(tempfile.gettempdir(), "chronos_p_sqli_bt.db")
MAX_SLEEP_SECONDS = 8  # plafond de securite pour ne pas bloquer le service indefiniment


def sql_sleep(n):
    try:
        seconds = min(float(n), MAX_SLEEP_SECONDS)
    except (TypeError, ValueError):
        seconds = 0
    if seconds > 0:
        time.sleep(seconds)
    return 0


def get_db():
    if "db" not in g:
        conn = sqlite3.connect(DB_PATH)
        conn.create_function("SLEEP", 1, sql_sleep)  # syntaxe MySQL, dispo ici aussi
        g.db = conn
    return g.db


def init_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE coupons (code TEXT PRIMARY KEY, discount INTEGER)")
    conn.execute("CREATE TABLE secrets (id INTEGER PRIMARY KEY, label TEXT, value TEXT)")
    conn.execute("INSERT INTO coupons VALUES ('WELCOME10', 10)")
    conn.execute("INSERT INTO coupons VALUES ('SUMMER20', 20)")
    conn.execute("INSERT INTO secrets VALUES (1, 'flag', ?)", (wrapped("p_sqli_bt"),))
    conn.commit()
    conn.close()


PAGE = """
<!doctype html><title>Verificateur de coupon</title>
<h2>Verifier un code promo</h2>
<form method="get">
  Code : <input name="code" value="{{ code }}">
  <button type="submit">Verifier</button>
</form>
{% if submitted %}<p>Merci, votre code a ete transmis au service de verification.</p>{% endif %}
<p style="color:#888">Le resultat de la verification n'est jamais affiche ici (traitement asynchrone).</p>
"""


@app.route("/")
def check():
    code = request.args.get("code", "")
    submitted = bool(code)
    if code:
        db = get_db()
        # VULNERABLE: concatenation directe. Le resultat n'est JAMAIS utilise dans la
        # reponse -> seul le delai de reponse fuit une info.
        query = "SELECT discount FROM coupons WHERE code = '%s'" % code
        try:
            db.execute(query).fetchone()
        except sqlite3.Error:
            pass
    return render_template_string(PAGE, code=code, submitted=submitted)


init_db()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5010, debug=False)
