"""Quête "Le Sceau Tronqué" -- hash SHA-256 publié TRONQUÉ à 16 bits (4 hex).

VOLONTAIREMENT VULNÉRABLE : le garde ne publie que les 4 premiers caractères
hexadécimaux (16 bits) du SHA-256 d'un jeton secret, en guise de "preuve de
possession" low-cost. 16 bits ne protègent rien : il n'existe que 65536
valeurs possibles, une collision (N'IMPORTE QUELLE chaîne dont le hash partage
ce préfixe, pas forcément le jeton d'origine) se trouve en quelques dizaines
de milliers d'essais -- à la portée d'un simple script, pas besoin de casser
le vrai jeton. Un oracle est nécessaire ici (pas une quête hors-ligne) : seul
le serveur peut confirmer qu'une collision proposée est valide.
"""

import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flask import Flask, jsonify, render_template_string, request  # noqa: E402

from challenges_data import wrapped  # noqa: E402

app = Flask(__name__)

SECRET_TOKEN = "coupon-royal-x7f3q9-chronos"
PUBLISHED_PREFIX = hashlib.sha256(SECRET_TOKEN.encode()).hexdigest()[:4]

PAGE = """
<!doctype html><title>Le Sceau Tronqué</title>
<h2>Le Sceau Tronqué</h2>
<p>Un garde publie, en guise de "preuve de possession" d'un jeton secret, les
<strong>4 premiers caractères hexadécimaux</strong> (16 bits) de son SHA-256 :</p>
<pre>{{ prefix }}</pre>
<p>Trouve N'IMPORTE QUELLE chaîne dont le SHA-256 partage ce même préfixe de
4 caractères -- pas besoin de retrouver le jeton d'origine -- puis soumets-la
ici :</p>
<form method="post" action="/verify">
  Chaîne candidate : <input name="candidate" style="width:420px"><br>
  <button type="submit">Vérifier</button>
</form>
{% if result %}<p>{{ result }}</p>{% endif %}
<p><em>API : <code>GET /</code> (JSON) et <code>POST /verify</code> avec
<code>{"candidate": "..."}</code>.</em></p>
"""


@app.route("/", methods=["GET"])
def index():
    if request.headers.get("Accept", "").startswith("application/json") or request.args.get("format") == "json":
        return jsonify({"published_prefix": PUBLISHED_PREFIX})
    return render_template_string(PAGE, prefix=PUBLISHED_PREFIX, result=None)


@app.route("/verify", methods=["POST"])
def verify():
    candidate = request.get_json(silent=True) or {}
    candidate = candidate.get("candidate") or request.form.get("candidate", "")
    digest = hashlib.sha256(candidate.encode()).hexdigest()
    ok = digest.startswith(PUBLISHED_PREFIX)
    if request.is_json:
        return jsonify({"ok": ok, "flag": wrapped("cr_hashtrunc") if ok else None})
    result = f"Collision valide ! Flag : {wrapped('cr_hashtrunc')}" if ok else "Pas de collision sur ce préfixe."
    return render_template_string(PAGE, prefix=PUBLISHED_PREFIX, result=result)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5020, debug=False)
