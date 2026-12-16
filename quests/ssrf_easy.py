"""Quête "Le Portier Distrait" -- SSRF (facile), panneau admin "local".

VOLONTAIREMENT VULNÉRABLE : aperçu d'URL sans restriction. Un panneau
d'administration tourne sur 127.0.0.1, en pensant être protégé puisqu'il
n'écoute que la boucle locale.

Adaptation CHRONOS : le port choisi pour ce panneau "local" (5091) diffère du
dépôt d'origine (qui utilisait 5001, déjà pris ici par la quête "L'Échoppe
Bavarde") -- seul le numéro de port change, la leçon ("127.0.0.1" n'est pas
une protection) reste identique. Le panneau refuse aussi tout accès qui ne
passe pas par le pivot `fetch_ssrf` (voir common_quests.py) : sans Docker,
rien d'autre n'empêcherait de le requêter en direct.
"""

import os
import sys
import threading

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flask import Flask, render_template_string, request  # noqa: E402

from challenges_data import wrapped  # noqa: E402
from common_quests import fetch_ssrf, require_internal_pivot  # noqa: E402

public_app = Flask("public")
admin_app = Flask("admin")

ROBOTS_TXT = """User-agent: *
Disallow: /?url=http://127.0.0.1:5091/admin
"""


@public_app.route("/robots.txt")
def robots():
    return ROBOTS_TXT, 200, {"Content-Type": "text/plain"}


PAGE = """
<!doctype html><title>Le Portier Distrait</title>
<h2>Le Portier Distrait</h2>
<p>Collez une URL pour en afficher le contenu (ex: http://example.com).</p>
<form method="get">
  URL : <input name="url" size="60" value="{{ url }}">
  <button type="submit">Aperçu</button>
</form>
<pre>{{ content }}</pre>
"""


@public_app.route("/")
def index():
    url = request.args.get("url", "")
    content = ""
    if url:
        try:
            # VULNERABLE: aucune restriction sur le schéma/hôte -> SSRF
            resp = fetch_ssrf(url)
            content = resp.text[:3000]
        except Exception as e:
            content = "Erreur: %s" % e
    return render_template_string(PAGE, url=url, content=content)


@admin_app.route("/admin")
def admin_panel():
    # Volontairement accessible UNIQUEMENT via 127.0.0.1:5091 -- l'équipe
    # pensait que ça suffisait à le protéger.
    blocked = require_internal_pivot(request)
    if blocked:
        return blocked
    return "Panneau d'administration interne.\nflag: " + wrapped("p_ssrf_easy")


def run_admin():
    admin_app.run(host="127.0.0.1", port=5091, debug=False)


if __name__ == "__main__":
    threading.Thread(target=run_admin, daemon=True).start()
    public_app.run(host="127.0.0.1", port=5018, debug=False)
