"""
Challenge LFI avec Filtre Contournable (Difficile) — "L'Archiviste Méfiant".
VOLONTAIREMENT VULNÉRABLE, avec deux "protections" imparfaites :

1. Liste blanche d'extension : le nom demandé doit se terminer par ".txt".
   Ça ne bloque rien ici, puisque la cible (/flag.txt) se termine déjà
   par ".txt" -- une liste blanche ne restreint que LA DESTINATION
   atteignable, jamais la possibilité de traverser les dossiers.
2. Filtre anti-traversal : `nom.replace("../", "")` en UNE SEULE passe,
   non récursive. "....//....//flag.txt" devient "../../flag.txt" après
   cette unique passe -- le filtre naïf se contourne en doublant les
   points et les barres.

Les erreurs sont volontairement génériques (pas de chemin complet affiché)
pour garder ce poste plus exigeant que "Le Scribe Négligent".
"""
import os
from flask import Flask, request, render_template_string

app = Flask(__name__)
ARCHIVES_DIR = "/app/archives"

ROBOTS_TXT = """User-agent: *
Disallow: /?doc=archives-sensibles.txt
"""


@app.route("/robots.txt")
def robots():
    return ROBOTS_TXT, 200, {"Content-Type": "text/plain"}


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


@app.route("/")
def index():
    doc = request.args.get("doc", "edit-du-jour.txt")
    if not doc.endswith(".txt"):
        return render_template_string(PAGE, doc=doc, content="Extension refusée : seuls les documents .txt sont consultables.")
    cleaned = clean_name(doc)
    path = os.path.join(ARCHIVES_DIR, cleaned)
    try:
        with open(path, "r", errors="replace") as f:
            content = f.read()
    except Exception:
        content = "Document introuvable aux archives."
    return render_template_string(PAGE, doc=doc, content=content)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
