"""
Challenge SSRF avec Liste Noire Contournable (Difficile) — "Le Portier Soupçonneux".
VOLONTAIREMENT VULNÉRABLE : contrairement aux deux autres postes SSRF, une
vraie liste noire de mots-clés d'hôte existe ("internal", "127.0.0.1",
"localhost", "169.254", "0.0.0.0", le nom exact du service interne). Elle
bloque bien toute tentative évidente.

Le service interne cible possède cependant un DEUXIÈME nom DNS sur le
réseau Docker (un alias "legacy-api-gateway", conservé pour compatibilité
après un renommage -- un cas très réaliste), qu'aucune règle de la liste
noire ne couvre puisqu'elle ne connaît que l'ancien nom.
"""
import os
import requests
from urllib.parse import urlparse
from flask import Flask, request, render_template_string

app = Flask(__name__)

BLOCKED_HOST_SUBSTRINGS = [
    "ssrf-hard-internal", "internal", "127.0.0.1", "localhost", "169.254", "0.0.0.0",
]

ROBOTS_TXT = """User-agent: *
Disallow: /?url=http://ssrf-hard-internal:5000/
"""


def host_is_blocked(url):
    host = (urlparse(url).hostname or "").lower()
    return any(bad in host for bad in BLOCKED_HOST_SUBSTRINGS)


@app.route("/robots.txt")
def robots():
    return ROBOTS_TXT, 200, {"Content-Type": "text/plain"}


PAGE = """
<!doctype html><title>Le Portier Soupçonneux</title>
<h2>Le Portier Soupçonneux</h2>
<p>Collez une URL pour en afficher le contenu. Les hôtes internes sont bloqués.</p>
<form method="get">
  URL : <input name="url" size="60" value="{{ url }}">
  <button type="submit">Aperçu</button>
</form>
<pre>{{ content }}</pre>
"""


@app.route("/")
def index():
    url = request.args.get("url", "")
    content = ""
    if url:
        if host_is_blocked(url):
            content = "Hôte bloqué par la politique de sécurité réseau."
        else:
            try:
                # VULNERABLE: la vérification porte seulement sur une liste noire
                # de noms d'hôte connus -- un alias réseau non répertorié passe.
                resp = requests.get(url, timeout=5)
                content = resp.text[:3000]
            except Exception as e:
                content = "Erreur: %s" % e
    return render_template_string(PAGE, url=url, content=content)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
