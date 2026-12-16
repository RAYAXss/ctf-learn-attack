"""Service "interne" cible du pivot SSRF normal (quête "Le Héraut Naïf").

Dans le dépôt d'origine, ce service tourne dans son propre conteneur Docker,
sans port publié : seul le réseau docker interne peut l'atteindre. Ici, sans
Docker, il tourne sur cette même machine -- voir common_quests.py pour
l'adaptation (en-tête secret ajouté uniquement par le pivot SSRF légitime).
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
    return "Service interne d'administration. Routes: /internal/status, /internal/flag"


@app.route("/internal/status")
def status():
    blocked = require_internal_pivot(request)
    if blocked:
        return blocked
    return {"status": "ok", "service": "internal-admin"}


@app.route("/internal/flag")
def flag():
    blocked = require_internal_pivot(request)
    if blocked:
        return blocked
    return {"flag": wrapped("p_ssrf")}


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5101, debug=False)
