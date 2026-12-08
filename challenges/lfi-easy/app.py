"""
Challenge LFI (Facile) — "Le Scribe Négligent".
VOLONTAIREMENT VULNÉRABLE : le nom de fichier demandé est passé à
os.path.join(BASE, nom) puis ouvert directement. Or en Python,
os.path.join IGNORE complètement son premier argument si le second est un
chemin ABSOLU (commence par "/") : os.path.join("/app/bibliotheque", "/flag.txt")
renvoie "/flag.txt", pas "/app/bibliotheque/flag.txt". Aucune séquence
"../" n'est même nécessaire ici -- juste un chemin absolu direct. Les
erreurs sont aussi affichées verbatim (message Python complet), pour
aider à comprendre ce qui se passe.
"""
import os
from flask import Flask, request, render_template_string

app = Flask(__name__)
BIBLIOTHEQUE_DIR = "/app/bibliotheque"

ROBOTS_TXT = """User-agent: *
Disallow: /?livre=notes-privees.txt
"""


@app.route("/robots.txt")
def robots():
    return ROBOTS_TXT, 200, {"Content-Type": "text/plain"}


PAGE = """
<!doctype html><title>Le Scribe Négligent</title>
<h2>Le Scribe Négligent</h2>
<p>Demandez un livre de la bibliothèque, le scribe ira vous le chercher.</p>
<form method="get">
  Livre : <input name="livre" value="{{ livre }}">
  <button type="submit">Consulter</button>
</form>
<pre>{{ content }}</pre>
"""


@app.route("/")
def index():
    livre = request.args.get("livre", "almanach.txt")
    # VULNERABLE: os.path.join avec un chemin absolu ignore BIBLIOTHEQUE_DIR,
    # et aucune validation n'empêche de sortir du dossier de toute façon.
    path = os.path.join(BIBLIOTHEQUE_DIR, livre)
    try:
        with open(path, "r", errors="replace") as f:
            content = f.read()
    except Exception as e:
        content = "Le scribe n'a pas trouvé ce livre : %s (chemin tenté : %s)" % (e, path)
    return render_template_string(PAGE, livre=livre, content=content)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
