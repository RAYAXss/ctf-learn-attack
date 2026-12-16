"""Quête "Le Grimoire Sans Loi" -- injection NoSQL (operator injection).

VOLONTAIREMENT VULNÉRABLE : le corps JSON est injecté tel quel dans la requête
Mongo. Adaptation CHRONOS : pas de vraie instance MongoDB -- `mongo_like_find_one`
(common_quests.py) émule exactement les opérateurs documentés dans le cours
($ne, $gt, $exists, $regex) sur une petite collection en mémoire.
"""

import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import jwt  # noqa: E402
from flask import Flask, jsonify, request  # noqa: E402

from challenges_data import wrapped  # noqa: E402
from common_quests import mongo_like_find_one  # noqa: E402

app = Flask(__name__)
JWT_SECRET = "dev-only-secret-not-for-production-use-32-bytes-min"

USERS = [
    {"username": "admin", "password": "Tr0ub4dor&3xtra2026", "role": "admin"},
    {"username": "alice", "password": "alicepass123", "role": "user"},
    {"username": "bob", "password": "bobby123", "role": "user"},
]


def authenticate(username, password):
    """Coeur de la vulnérabilité : `password` vient TEL QUEL du JSON envoyé par
    le client. Si c'est un objet (dict) au lieu d'une chaîne, il devient un
    opérateur de requête (ex: {"$ne": null}) au lieu d'une valeur comparée."""
    return mongo_like_find_one(USERS, {"username": username, "password": password})


def make_token(user):
    payload = {"username": user["username"], "role": user["role"], "iat": int(time.time())}
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")


def verify_token(token):
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    except jwt.PyJWTError:
        return None


@app.route("/api/login", methods=["POST"])
def login():
    body = request.get_json(force=True, silent=True) or {}
    username = body.get("username")
    password = body.get("password")
    user = authenticate(username, password)
    if not user:
        return jsonify({"error": "identifiants invalides"}), 401
    return jsonify({"token": make_token(user), "role": user["role"]})


@app.route("/api/admin")
def admin():
    auth = request.headers.get("Authorization", "")
    token = auth[7:] if auth.startswith("Bearer ") else ""
    claims = verify_token(token)
    if not claims:
        return jsonify({"error": "authentification requise"}), 401
    if claims.get("role") != "admin":
        return jsonify({"error": "reserve aux administrateurs"}), 403
    return jsonify({"message": "bienvenue admin", "flag": wrapped("p_sqli_nosql")})


@app.route("/")
def index():
    return (
        "<!doctype html><title>API nouvelle generation</title>"
        "<h2>API nouvelle generation (JSON only)</h2>"
        "<p>POST /api/login avec {\"username\": ..., \"password\": ...}</p>"
        "<p>GET /api/admin avec un header Authorization: Bearer &lt;token&gt;</p>"
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5011, debug=False)
