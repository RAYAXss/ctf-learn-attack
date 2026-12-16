"""Quête "Le Parchemin Allongé" -- attaque par extension de longueur (SHA-256 sans HMAC).

VOLONTAIREMENT VULNÉRABLE : le contrôle d'accès calcule un MAC "fait maison"
MAC = SHA256(secret || message), sans HMAC. SHA-256 (comme MD5/SHA-1) est une
construction de Merkle-Damgård : son état interne final EST le hash affiché.
Connaissant un couple (message, mac) valide et la LONGUEUR du secret (jamais
sa valeur), on peut reprendre ce hash comme nouvel état interne et continuer
le calcul pour obtenir le mac d'un message étendu (message || bourrage_MD ||
suffixe), sans jamais connaître le secret. Un oracle est nécessaire ici : seul
le serveur, qui connaît le secret, peut confirmer qu'un mac forgé est valide.
"""

import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flask import Flask, jsonify, render_template_string, request  # noqa: E402

from challenges_data import wrapped  # noqa: E402

app = Flask(__name__)

SECRET = bytes.fromhex("8f3a1c9d2e4b6071aa5c8d0e3f291b47")  # 16 octets, jamais exposés
ORIGINAL_MESSAGE = b"role=guest"
ORIGINAL_MAC = hashlib.sha256(SECRET + ORIGINAL_MESSAGE).hexdigest()

PAGE = """
<!doctype html><title>Le Parchemin Allongé</title>
<h2>Le Parchemin Allongé</h2>
<p>Le contrôle d'accès calcule <code>mac = SHA256(secret || message)</code>, sans HMAC.
Couple légitime observé sur le réseau :</p>
<pre>message       = {{ message }}
mac           = {{ mac }}
secret_length = {{ secret_length }} octets (jamais le secret lui-même)</pre>
<p>Forge un NOUVEAU message, plus long que l'original, qui accorde <code>role=admin</code>,
et son mac valide -- sans jamais connaître le secret -- puis soumets les deux ici (le
message forgé en hexadécimal) :</p>
<form method="post" action="/verify">
  Message forgé (hex) : <input name="message_hex" style="width:520px"><br>
  Mac forgé : <input name="mac" style="width:520px"><br>
  <button type="submit">Vérifier</button>
</form>
{% if result %}<p>{{ result }}</p>{% endif %}
<p><em>API : <code>GET /</code> (JSON) et <code>POST /verify</code> avec
<code>{"message_hex": "...", "mac": "..."}</code>.</em></p>
"""


@app.route("/", methods=["GET"])
def index():
    payload = {
        "message": ORIGINAL_MESSAGE.decode(),
        "mac": ORIGINAL_MAC,
        "secret_length": len(SECRET),
    }
    if request.headers.get("Accept", "").startswith("application/json") or request.args.get("format") == "json":
        return jsonify(payload)
    return render_template_string(PAGE, result=None, **payload)


def _check(message_hex, mac):
    try:
        message_bytes = bytes.fromhex(message_hex)
    except ValueError:
        return False
    if hashlib.sha256(SECRET + message_bytes).hexdigest() != mac:
        return False
    text = message_bytes.decode("latin1")
    grants_admin = "role=admin" in text
    is_extended = len(message_bytes) > len(ORIGINAL_MESSAGE)
    return grants_admin and is_extended


@app.route("/verify", methods=["POST"])
def verify():
    data = request.get_json(silent=True) or {}
    message_hex = data.get("message_hex") or request.form.get("message_hex", "")
    mac = data.get("mac") or request.form.get("mac", "")
    ok = _check(message_hex, mac)
    if request.is_json:
        return jsonify({"ok": ok, "flag": wrapped("cr_hashext") if ok else None})
    result = f"Forgerie valide ! Flag : {wrapped('cr_hashext')}" if ok else "Mac invalide ou droits insuffisants."
    payload = {"message": ORIGINAL_MESSAGE.decode(), "mac": ORIGINAL_MAC, "secret_length": len(SECRET)}
    return render_template_string(PAGE, result=result, **payload)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5021, debug=False)
