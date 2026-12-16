"""Quête "L'Archiviste Méfiant" -- LFI avec filtre contournable (difficile).

VOLONTAIREMENT VULNÉRABLE, deux protections imparfaites : (1) liste blanche
d'extension ".txt" -- ne protège que la destination, pas le chemin traversé ;
(2) filtre anti-traversal `nom.replace("../", "")` en UNE SEULE passe, non
récursive -- "....//....//flag.txt" redevient "../../flag.txt" après ce seul
passage.

Adaptation CHRONOS : système de fichiers simulé en mémoire (voir lfi.py).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flask import Flask, render_template_string, request  # noqa: E402

from challenges_data import wrapped  # noqa: E402

app = Flask(__name__)
ARCHIVES_DIR = "/app/archives"

VIRTUAL_FILES = {
    os.path.normpath(f"{ARCHIVES_DIR}/edit-du-jour.txt"): "Édition du jour : rien de sensible.",
    os.path.normpath(f"{ARCHIVES_DIR}/archives-sensibles.txt"): "Archives internes : rien d'utile ici non plus.",
    os.path.normpath("/flag.txt"): wrapped("p_lfi_hard"),
}

ROBOTS_TXT = """User-agent: *
Disallow: /?doc=archives-sensibles.txt
"""

PAGE = """
<!doctype html><title>L'Archiviste Méfiant</title>
<h2>L'Archiviste Méfiant</h2>
<p>Seuls les documents ".txt" des archives sont consultables.</p>
<form method="get">
  Document : <input name="doc" value="{{ doc }}">
  <button type="submit">Consulter</button>
</form>
<pre>{{ content }}</pre>
"""


def clean_name(name):
    # VULNERABLE: une seule passe, non récursive -> contournable en doublant
    # points et barres ("....//" redevient "../" après ce remplacement).
    return name.replace("../", "")


@app.route("/robots.txt")
def robots():
    return ROBOTS_TXT, 200, {"Content-Type": "text/plain"}


@app.route("/")
def index():
    doc = request.args.get("doc", "edit-du-jour.txt")
    if not doc.endswith(".txt"):
        return render_template_string(PAGE, doc=doc, content="Extension refusée : seuls les documents .txt sont consultables.")
    cleaned = clean_name(doc)
    path = os.path.normpath(os.path.join(ARCHIVES_DIR, cleaned))
    content = VIRTUAL_FILES.get(path, "Document introuvable aux archives.")
    return render_template_string(PAGE, doc=doc, content=content)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5017, debug=False)
