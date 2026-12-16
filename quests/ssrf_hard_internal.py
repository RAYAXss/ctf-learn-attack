"""Service "interne" cible du pivot SSRF difficile (quête "Le Portier Soupçonneux").

Joignable sous DEUX noms dans le dépôt d'origine : son nom de service normal
("ssrf-hard-internal", bloqué par la liste noire du portier) et un alias
réseau hérité ("legacy-api-gateway"), que la liste noire ne connaît pas. Ici,
les deux noms sont simplement réécrits vers ce même port par common_quests.py
-- fonctionnellement identique, sans avoir besoin d'un vrai DNS docker.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flask import Flask, request  # noqa: E402

from challenges_data import wrapped  # noqa: E402
from common_quests import require_internal_pivot  # noqa: E402

app = Flask(__name__)


@app.route("/")
def index():
    return "Passerelle API interne. Routes: /internal/status, /internal/flag"


@app.route("/internal/status")
def status():
    blocked = require_internal_pivot(request)
    if blocked:
        return blocked
    return {"status": "ok", "service": "legacy-api-gateway"}


@app.route("/internal/flag")
def flag():
    blocked = require_internal_pivot(request)
    if blocked:
        return blocked
    return {"flag": wrapped("p_ssrf_hard")}


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5102, debug=False)
