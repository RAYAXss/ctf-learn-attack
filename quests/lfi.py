"""Quête "La Bibliothèque Interdite" -- LFI / Path Traversal.

VOLONTAIREMENT VULNÉRABLE : le nom de fichier vient directement de
l'utilisateur et est concaténé au chemin sans normalisation -> traversal
possible vers /app/secret/flag.txt avec ../

Adaptation CHRONOS : système de fichiers SIMULÉ en mémoire (dict Python),
pour pouvoir lancer ce poste nativement sans risque d'exposer le vrai disque.
La résolution de chemin (os.path.join + os.path.normpath) est la même
opération, pure et sans E/S, qu'un vrai os.path.join + open() utiliserait --
seul le "disque" final (un dict au lieu du vrai système de fichiers) change.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flask import Flask, render_template_string, request  # noqa: E402

from challenges_data import wrapped  # noqa: E402

app = Flask(__name__)
PAGES_DIR = "/app/pages"

# "Disque" simulé : clé = chemin normalisé (os.path.normpath), valeur = contenu.
VIRTUAL_FILES = {
    os.path.normpath(f"{PAGES_DIR}/accueil.txt"): "Bienvenue au Portail de documentation.",
    os.path.normpath(f"{PAGES_DIR}/internal-docs.txt"): "Notes internes : rien de public ici.",
    os.path.normpath("/app/secret/flag.txt"): wrapped("p_lfi"),
}

ROBOTS_TXT = """User-agent: *
Disallow: /?page=internal-docs.txt
Disallow: /?page=archive/
Disallow: /?page=../secret/
"""

PAGE = """
<!doctype html><title>Portail de documentation</title>
<h2>Portail de documentation</h2>
<form method="get">
  Page: <input name="page" value="{{ page }}">
  <button type="submit">Afficher</button>
</form>
<pre>{{ content }}</pre>
"""


@app.route("/robots.txt")
def robots():
    return ROBOTS_TXT, 200, {"Content-Type": "text/plain"}


@app.route("/")
def index():
    page = request.args.get("page", "accueil.txt")
    # VULNERABLE: pas de normalisation/whitelist -> path traversal.
    path = os.path.normpath(os.path.join(PAGES_DIR, page))
    content = VIRTUAL_FILES.get(path, f"Erreur: [Errno 2] No such file or directory: '{path}'")
    return render_template_string(PAGE, page=page, content=content)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5004, debug=False)
