"""Quête "La Porte sans Verrou" -- brute force d'authentification.

VOLONTAIREMENT VULNÉRABLE : aucun rate-limit, aucun verrouillage de compte,
réponse différente selon que le login existe ou non (énumération), et mot de
passe admin faible présent dans une wordlist courante (quests/bruteforce/wordlist.txt).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flask import Flask, render_template_string, request  # noqa: E402

from challenges_data import wrapped  # noqa: E402

app = Flask(__name__)
ADMIN_PASSWORD = "dolphin99"  # présent dans quests/bruteforce/wordlist.txt
USERS = {"admin": ADMIN_PASSWORD, "support": "support123"}

ROBOTS_TXT = """User-agent: *
Disallow: /backup-login
Disallow: /old-intranet
"""

PAGE = """
<!doctype html><title>Intranet</title>
<h2>Connexion Intranet</h2>
<form method="post">
  Utilisateur: <input name="username"><br>
  Mot de passe: <input name="password" type="password"><br>
  <button type="submit">Se connecter</button>
</form>
{% if error %}<p style="color:red">{{ error }}</p>{% endif %}
{% if success %}<p style="color:green">{{ success }}</p>{% endif %}
"""


@app.route("/robots.txt")
def robots():
    return ROBOTS_TXT, 200, {"Content-Type": "text/plain"}


@app.route("/", methods=["GET", "POST"])
def login():
    error = None
    success = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        # VULNERABLE: pas de delai/lockout, et message different si le user existe
        if username not in USERS:
            error = "Utilisateur inconnu"
        elif USERS[username] != password:
            error = "Mot de passe incorrect"
        else:
            success = "Connecté en tant que %s." % username
            if username == "admin":
                success += " flag: " + wrapped("p_bruteforce")
    return render_template_string(PAGE, error=error, success=success)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5007, debug=False)
