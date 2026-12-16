"""Quête "Le Grimoire Téléversé" — upload de webshell PHP.

Le dépôt de parchemins accepte n'importe quel fichier et le sert ensuite depuis
`/uploads/<nom>`. Un fichier `.php` y est "exécuté" par le serveur : le joueur
téléverse un webshell (`<?php system($_GET['c']); ?>`) puis l'appelle.

Adaptation CHRONOS : le PHP est SIMULÉ (common_quests.php_render) — aucun
interpréteur PHP, aucune exécution réelle. Les fichiers téléversés vivent en
mémoire (dict), pas sur le disque. Le comportement observable reste fidèle.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flask import Flask, Response, render_template_string, request  # noqa: E402

from challenges_data import wrapped  # noqa: E402
from common_quests import PHP_POWERED_BY, php_render  # noqa: E402

app = Flask(__name__)
FLAG = wrapped("p_php_upload")

# Fichiers téléversés, en mémoire seulement : {nom: contenu}. Repart à neuf à
# chaque redémarrage du serveur.
UPLOADS = {}

PAGE = """<!doctype html>
<html lang="fr"><meta charset="utf-8"><title>Dépôt de Parchemins — upload.php</title>
<style>body{font-family:system-ui;max-width:680px;margin:40px auto;padding:0 16px;background:#0f1320;color:#e8e3d5}
input,button{font:inherit;padding:8px;border-radius:6px}
button{border:0;background:#c9a45c;color:#201505;font-weight:700}
pre{background:#060a14;padding:14px;border-radius:8px;border:1px solid #2a3550;white-space:pre-wrap}
code{color:#e8c886}a{color:#e8c886}</style>
<h2>Dépôt de Parchemins</h2>
<p>Téléverse un parchemin&nbsp;; il sera consultable dans la bibliothèque publique.</p>
<form method="post" enctype="multipart/form-data">
  <input type="file" name="f">
  <button type="submit">Téléverser</button>
</form>
{% if saved %}<p>Parchemin déposé&nbsp;: <a href="/uploads/{{ saved }}">/uploads/{{ saved }}</a></p>{% endif %}
<h3>Bibliothèque</h3>
<ul>{% for n in files %}<li><a href="/uploads/{{ n }}">{{ n }}</a></li>{% endfor %}</ul>
<hr><p style="color:#8a94ab;font-size:.9em">Aucune vérification de type&nbsp;: le dépôt
sert chaque fichier tel quel, et exécute les <code>.php</code>.</p>
</html>"""


@app.after_request
def _php_header(resp):
    resp.headers["X-Powered-By"] = PHP_POWERED_BY
    return resp


@app.route("/", methods=["GET", "POST"])
def index():
    saved = ""
    f = request.files.get("f")
    if request.method == "POST" and f and f.filename:
        name = os.path.basename(f.filename)
        UPLOADS[name] = f.read().decode("utf-8", "replace")
        saved = name
    return render_template_string(PAGE, files=sorted(UPLOADS), saved=saved)


@app.route("/uploads/<path:name>")
def serve_upload(name):
    name = os.path.basename(name)
    if name not in UPLOADS:
        return Response("Not Found", status=404)
    content = UPLOADS[name]
    if name.lower().endswith(".php"):
        # Simulation : le serveur "exécute" le PHP du fichier téléversé.
        return Response(php_render(content, request.args.to_dict(), FLAG), mimetype="text/html")
    return Response(content, mimetype="text/plain")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5023, debug=False)
