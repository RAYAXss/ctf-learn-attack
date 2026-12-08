"""
Challenge XSS Réfléchie (Facile) — "Le Tableau d'Annonces".
VOLONTAIREMENT VULNÉRABLE : le paramètre ?msg= est réinjecté tel quel dans
la page HTML, sans AUCUN échappement. Pas besoin de bot ici : le but est
simplement de prouver qu'on peut faire exécuter du HTML/JS arbitraire au
navigateur qui ouvre le lien (le tien, ou celui de n'importe qui à qui tu
enverrais l'URL).

Pour garder ce poste "facile" indépendant d'un vrai navigateur headless, le
serveur détecte lui-même un payload qui casserait le contexte HTML (balise
<script> ou gestionnaire d'événement on*=) et révèle le flag -- exactement
ce qu'un vrai navigateur exécuterait, puisque rien n'est échappé.
"""
import os
import re
from flask import Flask, request

app = Flask(__name__)
FLAG = os.environ.get("FLAG", "CTF{xss_r3fl3ch13_z3ro_f1ltr3_f4c1l3}")

ROBOTS_TXT = """User-agent: *
Disallow: /archives-internes
"""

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
    return ROBOTS_TXT, 200, {"Content-Type": "text/plain"}


@app.route("/")
def index():
    msg = request.args.get("msg", "aucune recherche effectuée")
    reward = ""
    if EXPLOIT_PATTERN.search(msg):
        reward = (
            "<p id=\"secret\" style=\"color:#2a6\">Ce script s'exécute bel et bien dans "
            "le navigateur — en vrai, il pourrait voler un cookie de session. "
            "flag: %s</p>" % FLAG
        )
    # VULNERABLE: `msg` est inséré tel quel dans le HTML, sans échappement.
    return PAGE % (msg, reward)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
