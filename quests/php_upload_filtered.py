"""Quête "Le Sceau du Scribe" — upload filtré, contourné par une balise PHP héritée.

Même dépôt que "Le Grimoire Téléversé", mais un filtre refuse désormais tout
fichier contenant la séquence `<?` (donc `<?php` et `<?=`). Le contournement :
la balise d'ouverture HÉRITÉE `<script language="php"> ... </script>`, qui
n'utilise pas `<?`. Elle était acceptée par PHP 5 et a été SUPPRIMÉE en PHP 7.0
(RFC « Remove alternative PHP tags ») — le filtre, lui, n'a jamais été mis à jour.

Adaptation CHRONOS : PHP SIMULÉ (common_quests.php_render) ; rien ne s'exécute
réellement. Le moteur reconnaît les deux syntaxes, le filtre une seule.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flask import Flask, Response, render_template_string, request  # noqa: E402

from challenges_data import wrapped  # noqa: E402
from common_quests import PHP_POWERED_BY, php_render  # noqa: E402

app = Flask(__name__)
FLAG = wrapped("p_php_filter")

UPLOADS = {}


def rejected(content):
    """Filtre naïf : refuse la balise PHP courante `<?`, ignore l'héritée."""
    return "<?" in content


PAGE = """<!doctype html>
<html lang="fr"><meta charset="utf-8"><title>Dépôt Scellé — upload.php</title>
<style>body{font-family:system-ui;max-width:680px;margin:40px auto;padding:0 16px;background:#0f1320;color:#e8e3d5}
input,button{font:inherit;padding:8px;border-radius:6px}
button{border:0;background:#c9a45c;color:#201505;font-weight:700}
.err{color:#e2725b}code{color:#e8c886}a{color:#e8c886}</style>
<h2>Dépôt Scellé</h2>
<p>Dépôt durci&nbsp;: tout parchemin contenant la balise <code>&lt;?</code> est rejeté.</p>
<form method="post" enctype="multipart/form-data">
  <input type="file" name="f">
  <button type="submit">Téléverser</button>
</form>
{% if error %}<p class="err">Rejeté&nbsp;: balise PHP <code>&lt;?</code> interdite.</p>{% endif %}
{% if saved %}<p>Parchemin déposé&nbsp;: <a href="/uploads/{{ saved }}">/uploads/{{ saved }}</a></p>{% endif %}
<h3>Bibliothèque</h3>
<ul>{% for n in files %}<li><a href="/uploads/{{ n }}">{{ n }}</a></li>{% endfor %}</ul>
</html>"""


@app.after_request
def _php_header(resp):
    resp.headers["X-Powered-By"] = PHP_POWERED_BY
    return resp


@app.route("/", methods=["GET", "POST"])
def index():
    saved = ""
    error = False
    f = request.files.get("f")
    if request.method == "POST" and f and f.filename:
        content = f.read().decode("utf-8", "replace")
        if rejected(content):
            error = True
        else:
            name = os.path.basename(f.filename)
            UPLOADS[name] = content
            saved = name
    return render_template_string(PAGE, files=sorted(UPLOADS), saved=saved, error=error)


@app.route("/uploads/<path:name>")
def serve_upload(name):
    name = os.path.basename(name)
    if name not in UPLOADS:
        return Response("Not Found", status=404)
    content = UPLOADS[name]
    if name.lower().endswith(".php"):
        return Response(php_render(content, request.args.to_dict(), FLAG), mimetype="text/html")
    return Response(content, mimetype="text/plain")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5024, debug=False)
