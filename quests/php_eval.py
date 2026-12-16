"""Quête "Le Parchemin Exécutable" — injection de code PHP via eval().

Une "calculatrice de runes" écrite en PHP évalue l'expression du joueur avec
`eval("return " . $_GET['expr'] . ";")`. Tout ce qui passe dans eval() est du
code PHP : `system('cat /flag.txt')` s'exécute donc comme une commande.

Adaptation CHRONOS (comme toutes les quêtes injection ici) : le PHP est
SIMULÉ (voir common_quests.php_eval_expr) — aucun interpréteur PHP, aucun
`subprocess`, aucun eval/exec Python sur l'entrée. Rien ne s'exécute sur la
machine hôte ; seul le comportement observable est fidèle.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flask import Flask, render_template_string, request  # noqa: E402

from challenges_data import wrapped  # noqa: E402
from common_quests import PHP_POWERED_BY, php_eval_expr  # noqa: E402

app = Flask(__name__)
FLAG = wrapped("p_php_eval")

PAGE = """<!doctype html>
<html lang="fr"><meta charset="utf-8"><title>Calculatrice de Runes — runes.php</title>
<style>body{font-family:system-ui;max-width:680px;margin:40px auto;padding:0 16px;background:#0f1320;color:#e8e3d5}
input{font:inherit;padding:8px;width:60%;background:#1a2032;color:#fff;border:1px solid #39465f;border-radius:6px}
button{font:inherit;padding:8px 16px;border:0;border-radius:6px;background:#c9a45c;color:#201505;font-weight:700}
pre{background:#060a14;padding:14px;border-radius:8px;border:1px solid #2a3550;white-space:pre-wrap}
code{color:#e8c886}</style>
<h2>Calculatrice de Runes</h2>
<p>Le scribe orc calcule le coût d'un rituel. Entre une expression arithmétique
(ex. <code>12*3+5</code>).</p>
<form method="get">
  <input name="expr" value="{{ expr }}" placeholder="2 + 2" autofocus>
  <button type="submit">Calculer</button>
</form>
{% if expr %}<p>Résultat&nbsp;:</p><pre>{{ output }}</pre>{% endif %}
<hr><p style="color:#8a94ab;font-size:.9em">Source&nbsp;:
<code>&lt;?php $r = eval("return " . $_GET['expr'] . ";"); echo $r; ?&gt;</code></p>
</html>"""


@app.after_request
def _php_header(resp):
    resp.headers["X-Powered-By"] = PHP_POWERED_BY
    return resp


@app.route("/")
def index():
    expr = request.args.get("expr", "")
    # Simulation de : eval("return " . $_GET['expr'] . ";")
    output = php_eval_expr(expr, FLAG) if expr else ""
    return render_template_string(PAGE, expr=expr, output=output)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5022, debug=False)
