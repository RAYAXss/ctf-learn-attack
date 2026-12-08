"""
Service interne — n'est PAS exposé au host (pas de port publié dans
docker-compose), joignable uniquement depuis le réseau docker interne.
Simule une API d'administration qu'on ne devrait jamais pouvoir
atteindre depuis l'extérieur.
"""
import os
from flask import Flask

app = Flask(__name__)
FLAG = os.environ.get("FLAG", "CTF{ssrf_p1v0t_1nt0_th3_1nt3rn4l_n3tw0rk}")


@app.route("/")
def index():
    return "Service interne d'administration. Routes: /internal/status, /internal/flag"


@app.route("/internal/status")
def status():
    return {"status": "ok", "service": "internal-admin"}


@app.route("/internal/flag")
def flag():
    return {"flag": FLAG}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
