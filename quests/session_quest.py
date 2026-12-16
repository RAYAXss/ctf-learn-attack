"""Quête "Le Sceau Falsifiable" -- attaque de session (cookie maison non signé).

VOLONTAIREMENT VULNÉRABLE : le cookie "token" est juste du JSON encodé en
base64, SANS signature ni vérification d'intégrité. Le serveur fait confiance
au champ "role" tel qu'il arrive -> modifiable côté client.
Compte de test : alice / alicepass123.
"""

import base64
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flask import Flask, make_response, render_template_string, request  # noqa: E402

from challenges_data import wrapped  # noqa: E402

app = Flask(__name__)
USERS = {"alice": "alicepass123"}


def make_token(username, role):
    payload = json.dumps({"user": username, "role": role}).encode()
    return base64.urlsafe_b64encode(payload).decode()


def read_token(token):
    try:
        data = base64.urlsafe_b64decode(token.encode())
        return json.loads(data)
    except Exception:
        return None


LOGIN_PAGE = """
<!doctype html><title>Connexion</title>
<h2>Connexion</h2>
<form method="post">
  Utilisateur: <input name="username"><br>
  Mot de passe: <input name="password" type="password"><br>
  <button type="submit">Se connecter</button>
</form>
<p>Compte de test: alice / alicepass123</p>
{% if error %}<p style="color:red">{{ error }}</p>{% endif %}
"""

PROFILE_PAGE = """
<!doctype html><title>Profil</title>
<h2>Bonjour {{ user }} (role={{ role }})</h2>
<p>Votre cookie "token" contient ces infos, encodées en base64 — regardez-le.</p>
<p><a href="/admin">Aller sur /admin</a></p>
"""

ADMIN_PAGE = """
<!doctype html><title>Admin</title>
<h2>Panneau admin</h2>
{% if ok %}<p>Flag: {{ flag }}</p>{% else %}<p style="color:red">Accès refusé (role != admin)</p>{% endif %}
"""


@app.route("/", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if USERS.get(username) == password:
            resp = make_response(render_template_string(PROFILE_PAGE, user=username, role="user"))
            # VULNERABLE: cookie non signe, le role est donc modifiable par le client
            resp.set_cookie("token", make_token(username, "user"))
            return resp
        error = "Identifiants invalides"
    return render_template_string(LOGIN_PAGE, error=error)


@app.route("/admin")
def admin():
    token = request.cookies.get("token", "")
    data = read_token(token)
    ok = bool(data and data.get("role") == "admin")
    return render_template_string(ADMIN_PAGE, ok=ok, flag=wrapped("p_session"))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5008, debug=False)
