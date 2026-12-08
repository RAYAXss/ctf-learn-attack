"""
Challenge IDOR — "Réseau Pro", mini réseau social.
VOLONTAIREMENT VULNÉRABLE : /api/user/<id>/profile vérifie seulement que
l'appelant est connecté (une session valide), jamais que <id> correspond
bien à SON PROPRE compte -> Insecure Direct Object Reference.
Compte de test fourni au joueur : alice / alicepass123 (id=2).
Le compte admin (id=1337) contient le flag dans son profil.
"""
import os
from flask import Flask, request, session, jsonify, render_template_string

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-not-for-prod")
FLAG = os.environ.get("FLAG", "CTF{1d0r_1ds_4r3_n0t_s3cr3ts}")

ROBOTS_TXT = """User-agent: *
Disallow: /api/user/
"""

USERS = {
    2: {"username": "alice", "password": "alicepass123", "bio": "Pentester en herbe", "notes": "RAS"},
    3: {"username": "bob", "password": "bobpass123", "bio": "Dev backend", "notes": "RAS"},
    1337: {"username": "admin", "password": "N3v3rGu3ss!", "bio": "Administrateur", "notes": "flag: " + FLAG},
}
USERNAME_TO_ID = {u["username"]: uid for uid, u in USERS.items()}

LOGIN_PAGE = """
<!doctype html><title>Réseau Pro - Connexion</title>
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
<!doctype html><title>Mon profil</title>
<h2>Connecté en tant que {{ username }} (id={{ user_id }})</h2>
<p>Essayez : <code>/api/user/{{ user_id }}/profile</code> puis changez l'id dans l'URL.</p>
<pre id="data"></pre>
<script>
fetch('/api/user/{{ user_id }}/profile').then(r => r.json()).then(d => {
  document.getElementById('data').textContent = JSON.stringify(d, null, 2);
});
</script>
"""


@app.route("/robots.txt")
def robots():
    return ROBOTS_TXT, 200, {"Content-Type": "text/plain"}


@app.route("/", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        uid = USERNAME_TO_ID.get(username)
        if uid and USERS[uid]["password"] == password:
            session["user_id"] = uid
            return render_template_string(PROFILE_PAGE, username=username, user_id=uid)
        error = "Identifiants invalides"
    return render_template_string(LOGIN_PAGE, error=error)


@app.route("/api/user/<int:user_id>/profile")
def api_profile(user_id):
    if "user_id" not in session:
        return jsonify({"error": "non authentifié"}), 401
    # VULNERABLE: aucune vérification que user_id == session["user_id"] -> IDOR
    user = USERS.get(user_id)
    if not user:
        return jsonify({"error": "utilisateur introuvable"}), 404
    return jsonify({"id": user_id, "username": user["username"], "bio": user["bio"], "notes": user["notes"]})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
