"""Quête "Le Scribe Négligent" -- LFI (facile), bug os.path.join + chemin absolu.

VOLONTAIREMENT VULNÉRABLE : `os.path.join(base, chemin)` ignore complètement
`base` si `chemin` est un chemin absolu (commence par "/") -- comportement
Python documenté et volontaire, ignoré par la plupart des développeurs. Pas de
"../" nécessaire ici, juste un chemin absolu direct.

Adaptation CHRONOS : système de fichiers simulé en mémoire (voir lfi.py) --
`os.path.join` lui-même est le VRAI appel Python (le bug démontré est donc
authentique), seule l'ouverture finale du fichier passe par un dict au lieu
du vrai disque.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flask import Flask, render_template_string, request  # noqa: E402

from challenges_data import wrapped  # noqa: E402

app = Flask(__name__)
BIBLIOTHEQUE_DIR = "/app/bibliotheque"

# Clés = résultat EXACT de os.path.join(BIBLIOTHEQUE_DIR, <nom>), sans normpath --
# c'est justement ce comportement brut de os.path.join qu'on veut démontrer.
VIRTUAL_FILES = {
    os.path.join(BIBLIOTHEQUE_DIR, "almanach.txt"): "Almanach du royaume, édition courante. Rien de secret ici.",
    os.path.join(BIBLIOTHEQUE_DIR, "notes-privees.txt"): (
        "Le vrai registre scellé n'est pas ici -- il est à la racine de la tour."
    ),
    "/flag.txt": wrapped("p_lfi_easy"),
}

ROBOTS_TXT = """User-agent: *
Disallow: /?livre=notes-privees.txt
"""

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


@app.route("/robots.txt")
def robots():
    return ROBOTS_TXT, 200, {"Content-Type": "text/plain"}


@app.route("/")
def index():
    livre = request.args.get("livre", "almanach.txt")
    # VULNERABLE: os.path.join avec un chemin absolu ignore BIBLIOTHEQUE_DIR.
    path = os.path.join(BIBLIOTHEQUE_DIR, livre)
    if path in VIRTUAL_FILES:
        content = VIRTUAL_FILES[path]
    else:
        content = "Le scribe n'a pas trouvé ce livre : [Errno 2] No such file or directory (chemin tenté : %s)" % path
    return render_template_string(PAGE, livre=livre, content=content)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5016, debug=False)
