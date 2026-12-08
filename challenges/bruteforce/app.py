"""
Challenge Brute Force — "Intranet", portail de connexion.
VOLONTAIREMENT VULNÉRABLE : aucun rate-limit, aucun verrouillage de compte,
réponse différente selon que le login existe ou non (permet d'énumérer les
comptes), et mot de passe admin faible présent dans une wordlist courante.
"""
import os
from flask import Flask, request, render_template_string

app = Flask(__name__)
FLAG = os.environ.get("FLAG", "CTF{n0_r4t3_l1m1t_n0_mercy}")
USERS = {
    "admin": os.environ.get("ADMIN_PASSWORD", "dolphin99"),
    "support": "support123",
}

ROBOTS_TXT = """User-agent: *
Disallow: /backup-login
Disallow: /old-intranet
"""


@app.route("/robots.txt")
def robots():
    return ROBOTS_TXT, 200, {"Content-Type": "text/plain"}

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


@app.route("/", methods=["GET", "POST"])
def login():
    error = None
    success = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        # VULNERABLE: pas de delay/lockout, et message different si le user existe
        if username not in USERS:
            error = "Utilisateur inconnu"
        elif USERS[username] != password:
            error = "Mot de passe incorrect"
        else:
            success = "Connecté en tant que %s." % username
            if username == "admin":
                success += " flag: " + FLAG
    return render_template_string(PAGE, error=error, success=success)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
