"""
Challenge SQLi — Blind Time-Based.
VOLONTAIREMENT VULNÉRABLE : ne jamais déployer tel quel sur un service exposé à Internet.

Ici, la réponse HTTP est TOUJOURS identique, qu'importe la requête ou son résultat
("totalement aveugle") : le seul signal exploitable est le délai de réponse.

Note pédagogique : la base est SQLite (pas de SLEEP() natif), mais une fonction SQL
"SLEEP(n)" est enregistrée manuellement pour que tu puisses pratiquer exactement la
même syntaxe qu'en MySQL (AND SLEEP(5)) — transférable telle quelle sur une vraie cible.
"""
import os
import sqlite3
import time
from flask import Flask, request, render_template_string, g

app = Flask(__name__)
DB_PATH = "/tmp/coupons.db"
FLAG = os.environ.get("FLAG", "CTF{t1m3_b4s3d_bl1nd_p4t13nc3_1s_4_v1rtu3}")
MAX_SLEEP_SECONDS = 8  # plafond de sécurité pour ne pas bloquer le service indéfiniment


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
    conn.execute("INSERT INTO secrets VALUES (1, 'flag', ?)", (FLAG,))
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
        # VULNERABLE: concatenation directe. Le resultat n'est JAMAIS utilise dans la reponse
        # (ni son contenu, ni sa presence/absence) -> seul le delai de reponse fuit une info.
        query = "SELECT discount FROM coupons WHERE code = '%s'" % code
        try:
            db.execute(query).fetchone()
        except sqlite3.Error:
            pass
    return render_template_string(PAGE, code=code, submitted=submitted)


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
