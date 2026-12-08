"""
Challenge IDOR (Facile) — "Les Reçus du Marchand".
VOLONTAIREMENT VULNÉRABLE : aucune authentification n'existe sur ce site, et
aucun contrôle d'accès n'est fait sur /recu/<id> : n'importe qui peut lire
n'importe quel reçu en changeant simplement le numéro dans l'URL. C'est la
forme la plus simple d'IDOR : même pas besoin d'être connecté.
"""
import os
from flask import Flask, request, render_template_string, url_for

app = Flask(__name__)
FLAG = os.environ.get("FLAG", "CTF{1d0r_f4c1l3_n0_4uth_4t_4ll}")

RECEIPTS = {
    1: {
        "client": "Service Interne",
        "items": "Commande de test (configuration initiale de la boutique)",
        "total": "0,00 écu",
        "note": "NE PAS SUPPRIMER CE REÇU — flag: " + FLAG,
    },
    2: {"client": "Dame Yolande", "items": "1x Potion de soin, 2x Pain de voyage", "total": "14,50 écus", "note": None},
    3: {"client": "Sire Aldric", "items": "1x Épée courte en acier", "total": "22,00 écus", "note": None},
    4: {"client": "Guilde des Marchands", "items": "Abonnement mensuel à l'étal", "total": "5,00 écus", "note": None},
}
NEXT_ID = [5]

ROBOTS_TXT = """User-agent: *
Disallow: /recu/1
"""


@app.route("/robots.txt")
def robots():
    return ROBOTS_TXT, 200, {"Content-Type": "text/plain"}


INDEX = """
<!doctype html><title>Les Reçus du Marchand</title>
<h2>Passer une commande</h2>
<form method="post">
  Votre nom : <input name="client"><br>
  Articles : <input name="items"><br>
  <button type="submit">Commander</button>
</form>
{% if link %}<p>Commande enregistrée. Votre reçu : <a href="{{ link }}">{{ link }}</a></p>{% endif %}
"""

RECEIPT_PAGE = """
<!doctype html><title>Reçu #{{ id }}</title>
<h2>Reçu de commande #{{ id }}</h2>
<p><b>Client :</b> {{ r.client }}</p>
<p><b>Articles :</b> {{ r.items }}</p>
<p><b>Total :</b> {{ r.total }}</p>
{% if r.note %}<p style="color:#555"><i>{{ r.note }}</i></p>{% endif %}
"""


@app.route("/", methods=["GET", "POST"])
def index():
    link = None
    if request.method == "POST":
        rid = NEXT_ID[0]
        NEXT_ID[0] += 1
        RECEIPTS[rid] = {
            "client": request.form.get("client", "")[:80],
            "items": request.form.get("items", "")[:200],
            "total": "—",
            "note": None,
        }
        link = url_for("receipt", rid=rid)
    return render_template_string(INDEX, link=link)


@app.route("/recu/<int:rid>")
def receipt(rid):
    # VULNERABLE: aucune session, aucun propriétaire vérifié -> IDOR pur
    r = RECEIPTS.get(rid)
    if not r:
        return "Reçu introuvable.", 404
    return render_template_string(RECEIPT_PAGE, id=rid, r=r)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
