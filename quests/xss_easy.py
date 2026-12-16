"""Quête "Le Tableau d'Annonces" -- XSS réfléchie (facile), sans filtre.

VOLONTAIREMENT VULNÉRABLE : ?msg= est réinjecté tel quel. Pas de bot ici : le
serveur détecte lui-même un payload qui casserait le contexte HTML (<script>
ou on*=) et révèle le flag -- exactement ce qu'un vrai navigateur exécuterait,
puisque rien n'est échappé.
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flask import Flask, request  # noqa: E402

from challenges_data import wrapped  # noqa: E402

app = Flask(__name__)

PAGE = """<!doctype html>
<html>
<head><title>Le Tableau d'Annonces</title></head>
<body>
<h2>Tableau d'Annonces du Village</h2>
<form>
  Rechercher une annonce : <input name="msg">
  <button type="submit">Chercher</button>
</form>
<p>Résultat de recherche pour : %s</p>
%s
</body>
</html>"""

EXPLOIT_PATTERN = re.compile(r"<\s*script\b|on\w+\s*=", re.I)


@app.route("/robots.txt")
def robots():
    return "User-agent: *\nDisallow: /archives-internes\n", 200, {"Content-Type": "text/plain"}


@app.route("/")
def index():
    msg = request.args.get("msg", "aucune recherche effectuée")
    reward = ""
    if EXPLOIT_PATTERN.search(msg):
        reward = (
            "<p id=\"secret\" style=\"color:#2a6\">Ce script s'exécute bel et bien dans "
            "le navigateur — en vrai, il pourrait voler un cookie de session. "
            "flag: %s</p>" % wrapped("p_xss_easy")
        )
    # VULNERABLE: `msg` est inséré tel quel dans le HTML, sans échappement.
    return PAGE % (msg, reward)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5014, debug=False)
