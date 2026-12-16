"""Quête "Le Héraut Naïf" -- SSRF, pivot vers un service interne.

VOLONTAIREMENT VULNÉRABLE : l'aperçu d'URL récupère n'importe quelle URL
fournie par l'utilisateur, côté serveur, sans restriction de schéma ni
d'hôte -- `fetch_ssrf` (common_quests.py) fait exactement `requests.get(url)`,
en resolvant juste le nom "ssrf-internal" vers son port local réel puisqu'il
n'y a plus de DNS docker pour le faire.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flask import Flask, render_template_string, request  # noqa: E402

from common_quests import fetch_ssrf  # noqa: E402

app = Flask(__name__)

ROBOTS_TXT = """User-agent: *
Disallow: /?url=http://ssrf-internal:5000/
Disallow: /internal-status
"""

PAGE = """
<!doctype html><title>Aperçu de lien</title>
<h2>Aperçu de lien</h2>
<p>Collez une URL pour en afficher le contenu (ex: http://example.com).</p>
<form method="get">
  URL: <input name="url" size="60" value="{{ url }}">
  <button type="submit">Aperçu</button>
</form>
<pre>{{ content }}</pre>
"""


@app.route("/robots.txt")
def robots():
    return ROBOTS_TXT, 200, {"Content-Type": "text/plain"}


@app.route("/")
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


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5005, debug=False)
