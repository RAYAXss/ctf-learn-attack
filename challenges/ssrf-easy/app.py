"""
Challenge SSRF (Facile) — "Le Portier Distrait".
VOLONTAIREMENT VULNÉRABLE : une fonctionnalité d'aperçu d'URL récupère
n'importe quelle adresse côté serveur, sans restriction de schéma ni
d'hôte -- comme le poste SSRF "Normal". La différence ici : pas besoin
de connaître un autre service Docker. Un petit panneau d'administration
tourne DANS LE MÊME CONTENEUR, mais écoute uniquement sur 127.0.0.1 (la
boucle locale), en pensant être protégé puisque Docker ne publie pas ce
port vers l'extérieur. Mais "127.0.0.1" désigne toujours la machine qui
exécute le code -- et la fonctionnalité d'aperçu, elle, tourne sur CETTE
MÊME machine. Un SSRF vers 127.0.0.1 l'atteint directement.
"""
import os
import threading
import requests
from flask import Flask, request, render_template_string

FLAG = os.environ.get("FLAG", "CTF{ssrf_f4c1l3_l0c4lh0st_4dm1n_p4n3l}")

public_app = Flask("public")
admin_app = Flask("admin")

ROBOTS_TXT = """User-agent: *
Disallow: /?url=http://127.0.0.1:5001/admin
"""


@public_app.route("/robots.txt")
def robots():
    return ROBOTS_TXT, 200, {"Content-Type": "text/plain"}


PAGE = """
<!doctype html><title>Le Portier Distrait</title>
<h2>Le Portier Distrait</h2>
<p>Collez une URL pour en afficher le contenu (ex: http://example.com).</p>
<form method="get">
  URL : <input name="url" size="60" value="{{ url }}">
  <button type="submit">Aperçu</button>
</form>
<pre>{{ content }}</pre>
"""


@public_app.route("/")
def index():
    url = request.args.get("url", "")
    content = ""
    if url:
        try:
            # VULNERABLE: aucune restriction sur le schéma/hôte -> SSRF
            resp = requests.get(url, timeout=5)
            content = resp.text[:3000]
        except Exception as e:
            content = "Erreur: %s" % e
    return render_template_string(PAGE, url=url, content=content)


@admin_app.route("/admin")
def admin_panel():
    # Volontairement accessible UNIQUEMENT via 127.0.0.1 (voir run_admin ci-dessous) --
    # l'équipe pensait que ça suffisait à le protéger.
    return "Panneau d'administration interne.\nflag: " + FLAG


def run_admin():
    admin_app.run(host="127.0.0.1", port=5001)


if __name__ == "__main__":
    threading.Thread(target=run_admin, daemon=True).start()
    public_app.run(host="0.0.0.0", port=5000)
