"""
Challenge LFI / Path Traversal — "Portail de documentation".
VOLONTAIREMENT VULNÉRABLE : le nom de fichier vient directement de l'utilisateur
et est concaténé au chemin, sans normalisation ni liste blanche -> traversal
possible vers /app/secret/flag.txt avec ../
"""
import os
from flask import Flask, request, render_template_string

app = Flask(__name__)
PAGES_DIR = "/app/pages"

ROBOTS_TXT = """User-agent: *
Disallow: /?page=internal-docs.txt
Disallow: /?page=archive/
Disallow: /?page=../secret/
"""


@app.route("/robots.txt")
def robots():
    return ROBOTS_TXT, 200, {"Content-Type": "text/plain"}


PAGE = """
<!doctype html><title>Portail de documentation</title>
<h2>Portail de documentation</h2>
<form method="get">
  Page: <input name="page" value="{{ page }}">
  <button type="submit">Afficher</button>
</form>
<pre>{{ content }}</pre>
"""


@app.route("/")
def index():
    page = request.args.get("page", "accueil.txt")
    # VULNERABLE: pas de normalisation/whitelist -> path traversal
    path = os.path.join(PAGES_DIR, page)
    try:
        with open(path, "r", errors="replace") as f:
            content = f.read()
    except Exception as e:
        content = "Erreur: %s" % e
    return render_template_string(PAGE, page=page, content=content)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
