"""
Challenge SSRF — "Aperçu de lien", app publique exposée au joueur.
VOLONTAIREMENT VULNÉRABLE : la fonctionnalité "aperçu d'URL" récupère
n'importe quelle URL fournie par l'utilisateur, côté serveur, sans
restriction de schéma ni d'hôte. Elle peut donc être utilisée pour
pivoter vers le réseau interne (ssrf-internal, non exposé au host).
"""
import requests
from flask import Flask, request, render_template_string

app = Flask(__name__)

ROBOTS_TXT = """User-agent: *
Disallow: /?url=http://ssrf-internal:5000/
Disallow: /internal-status
"""


@app.route("/robots.txt")
def robots():
    return ROBOTS_TXT, 200, {"Content-Type": "text/plain"}


PAGE = """
<!doctype html><title>Aperçu de lien</title>
<h2>Aperçu de lien</h2>
<p>Collez une URL pour en afficher le contenu (ex: http://example.com).</p>
<form method="get">
  URL: <input name="url" size="60" value="{{ url }}">
  <button type="submit">Aperçu</button>
</form>
<pre>{{ content }}</pre>
"""


@app.route("/")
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


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
