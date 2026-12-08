"""
Challenge NoSQL Injection — "API nouvelle génération".
VOLONTAIREMENT VULNÉRABLE : ne jamais déployer tel quel sur un service exposé à Internet.

Pas de SQL ici : MongoDB, et une injection d'opérateurs (operator injection) — le grand classique
des API JSON mal validées. Le corps de la requête est injecté TEL QUEL dans la requête Mongo,
donc un attaquant qui envoie un objet au lieu d'une chaîne (ex: {"$ne": null}) peut transformer
la condition d'authentification.
"""
import os
import time
import jwt
from flask import Flask, request, jsonify
from pymongo import MongoClient
from pymongo.errors import PyMongoError

app = Flask(__name__)
FLAG = os.environ.get("FLAG", "CTF{n0sql_0p3r4t0r_1nj3ct10n_byp4ss3d_4uth}")
JWT_SECRET = os.environ.get("JWT_SECRET", "dev-only-secret-not-for-production-use-32-bytes-min")
MONGO_URL = os.environ.get("MONGO_URL", "mongodb://mongo-nosql:27017")

client = MongoClient(MONGO_URL, serverSelectionTimeoutMS=3000)
db = client["nextgen"]


def seed():
    # Le conteneur mongo-nosql peut encore démarrer quand celui-ci tente de s'y connecter
    # (depends_on garantit l'ordre de démarrage, pas la disponibilité) : on réessaie un peu.
    for attempt in range(30):
        try:
            db.users.delete_many({})
            db.users.insert_many([
                {"username": "admin", "password": os.environ.get("ADMIN_PASSWORD", "Tr0ub4dor&3xtra2026"), "role": "admin"},
                {"username": "alice", "password": "alicepass123", "role": "user"},
                {"username": "bob", "password": "bobby123", "role": "user"},
            ])
            return
        except PyMongoError:
            time.sleep(1)
    raise RuntimeError("Impossible de joindre mongo-nosql après 30 tentatives")


def authenticate(username, password):
    """Coeur de la vulnérabilité, isolé pour être testable indépendamment de Flask/Mongo réel.

    VULNERABLE: username/password viennent directement du JSON envoyé par le client et sont
    passés TELS QUELS à find_one(). Si le client envoie un objet (dict) au lieu d'une chaîne,
    cet objet devient un opérateur MongoDB (ex: {"$ne": null}, {"$gt": ""}) au lieu d'une valeur
    littérale à comparer -> contournement d'authentification.
    """
    return db.users.find_one({"username": username, "password": password})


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
    return jsonify({"message": "bienvenue admin", "flag": FLAG})


@app.route("/")
def index():
    return (
        "<!doctype html><title>API nouvelle generation</title>"
        "<h2>API nouvelle generation (JSON only)</h2>"
        "<p>POST /api/login avec {\"username\": ..., \"password\": ...}</p>"
        "<p>GET /api/admin avec un header Authorization: Bearer &lt;token&gt;</p>"
    )


seed()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
