"""
Service interne cible du poste SSRF Difficile — n'est PAS exposé au host.
Joignable sur le réseau Docker sous DEUX noms : son nom de service normal
("ssrf-hard-internal", bloqué par la liste noire du portier) ET un alias
réseau hérité ("legacy-api-gateway", conservé après un renommage, que la
liste noire ne connaît pas).
"""
import os
from flask import Flask

app = Flask(__name__)
FLAG = os.environ.get("FLAG", "CTF{bl4ckl1st_f0rg0t_th3_l3g4cy_4l14s}")


@app.route("/")
def index():
    return "Passerelle API interne. Routes: /internal/status, /internal/flag"


@app.route("/internal/status")
def status():
    return {"status": "ok", "service": "legacy-api-gateway"}


@app.route("/internal/flag")
def flag():
    return {"flag": FLAG}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
