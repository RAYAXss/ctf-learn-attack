"""
Challenge IDOR (Difficile) — "Le Registre du Chancelier".
VOLONTAIREMENT VULNÉRABLE, en deux temps :

1. Un annuaire public (/api/annuaire) sur-partage les UUID internes des
   citoyens, y compris celui du Chancelier, alors qu'il ne devrait exposer
   qu'un nom et un rôle.
2. La lecture d'un dossier (GET /api/registre/<uuid>) vérifie qu'un JWT
   valide est présent, mais oublie de vérifier que CE dossier appartient
   bien au porteur du jeton -> IDOR vertical classique sur un identifiant
   non énumérable (il faut d'abord le "fuiter" via l'étape 1).

L'écriture (PATCH), elle, vérifie correctement la propriété -- exprès,
pour montrer qu'une appli peut protéger une route et en oublier une autre.
"""
import os
import time
import uuid as uuidlib

import jwt
from flask import Flask, request, jsonify

app = Flask(__name__)
FLAG = os.environ.get("FLAG", "CTF{b0l4_g3t_r0ut3_f0rg0t_th3_0wn3rsh1p_ch3ck}")
JWT_SECRET = os.environ.get("JWT_SECRET", "chancellerie-royaume-polygone-secret-dev-only-32o")

CITIZENS = {}


def _mk(name, role, password=None, notes=""):
    cid = str(uuidlib.uuid4())
    CITIZENS[cid] = {
        "uuid": cid,
        "nom": name,
        "role": role,
        "password": password,
        "notes_privees": notes,
    }
    return cid


_mk("Alice la Marchande", "citoyen", password="alicepass123", notes="RAS")
_mk("Bob le Forgeron", "citoyen", password="bobpass123", notes="RAS")
CHANCELIER_ID = _mk(
    "Chancelier Varen", "chancelier", password=None,
    notes="Dossier scellé du Chancelier — flag: " + FLAG,
)

USERNAME_TO_ID = {c["nom"]: c["uuid"] for c in CITIZENS.values() if c["password"]}

ROBOTS_TXT = """User-agent: *
Disallow: /api/registre/
"""


@app.route("/robots.txt")
def robots():
    return ROBOTS_TXT, 200, {"Content-Type": "text/plain"}


INDEX = """
<!doctype html><title>Le Registre du Chancelier</title>
<h2>Registre Civil du Royaume</h2>
<p>Connectez-vous : <code>POST /api/login {"nom": "...", "password": "..."}</code></p>
<p>Comptes de test : <b>Alice la Marchande</b> / alicepass123, <b>Bob le Forgeron</b> / bobpass123</p>
<p>Annuaire public (sans connexion) : <code>GET /api/annuaire?nom=...</code></p>
<p>Consulter un dossier : <code>GET /api/registre/&lt;uuid&gt;</code> (jeton requis)</p>
"""


@app.route("/")
def index():
    return INDEX


def make_token(cid):
    payload = {"sub": cid, "iat": int(time.time()), "exp": int(time.time()) + 3600}
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")


def current_citizen():
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return None
    try:
        claims = jwt.decode(auth[7:], JWT_SECRET, algorithms=["HS256"])
    except jwt.PyJWTError:
        return None
    return CITIZENS.get(claims.get("sub"))


@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    nom = data.get("nom", "")
    password = data.get("password", "")
    cid = USERNAME_TO_ID.get(nom)
    if not cid or CITIZENS[cid]["password"] != password:
        return jsonify({"error": "identifiants invalides"}), 401
    return jsonify({"token": make_token(cid), "uuid": cid})


@app.route("/api/annuaire")
def annuaire():
    # "Fonctionnalité" annuaire public : recherche par nom, sans authentification.
    # VULNERABLE: renvoie l'UUID interne de chaque citoyen, y compris le
    # Chancelier, alors que seul le nom et le rôle devraient être publics.
    q = request.args.get("nom", "").strip().lower()
    results = [
        {"nom": c["nom"], "role": c["role"], "uuid": c["uuid"]}
        for c in CITIZENS.values()
        if q in c["nom"].lower()
    ]
    return jsonify({"resultats": results})


@app.route("/api/registre/<cid>")
def get_registre(cid):
    citizen = current_citizen()
    if not citizen:
        return jsonify({"error": "jeton manquant ou invalide"}), 401
    target = CITIZENS.get(cid)
    if not target:
        return jsonify({"error": "dossier introuvable"}), 404
    # VULNERABLE: aucune vérification que `citizen` a le droit de lire `target`.
    # N'importe quel citoyen authentifié peut lire N'IMPORTE QUEL dossier,
    # du moment qu'il en connaît l'UUID.
    return jsonify({
        "uuid": target["uuid"],
        "nom": target["nom"],
        "role": target["role"],
        "notes_privees": target["notes_privees"],
    })


@app.route("/api/registre/<cid>", methods=["PATCH"])
def patch_registre(cid):
    citizen = current_citizen()
    if not citizen:
        return jsonify({"error": "jeton manquant ou invalide"}), 401
    target = CITIZENS.get(cid)
    if not target:
        return jsonify({"error": "dossier introuvable"}), 404
    # Ici, en revanche, la propriété EST vérifiée correctement.
    if citizen["uuid"] != target["uuid"] and citizen["role"] != "chancelier":
        return jsonify({"error": "accès refusé"}), 403
    data = request.get_json(silent=True) or {}
    if "notes_privees" in data:
        target["notes_privees"] = str(data["notes_privees"])[:500]
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
