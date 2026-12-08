"""
Challenge Command Injection — "Ping Checker".
VOLONTAIREMENT VULNÉRABLE : la commande système est construite par
concaténation de chaînes avec shell=True, sans validation ni liste blanche.
Le flag est dans /flag.txt, lisible par l'utilisateur du conteneur.
"""
import subprocess
from flask import Flask, request, render_template_string

app = Flask(__name__)

PAGE = """
<!doctype html><title>Ping Checker</title>
<h2>Ping Checker</h2>
<p>Entrez une adresse ou un nom d'hôte à tester.</p>
<form method="post">
  Host: <input name="host" value="{{ host }}">
  <button type="submit">Ping</button>
</form>
<pre>{{ output }}</pre>
"""


@app.route("/", methods=["GET", "POST"])
def index():
    host = ""
    output = ""
    if request.method == "POST":
        host = request.form.get("host", "")
        # VULNERABLE: shell=True + concatenation -> injection de commande
        cmd = "ping -c 1 " + host
        try:
            output = subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT, timeout=10).decode(errors="replace")
        except subprocess.CalledProcessError as e:
            output = (e.output or b"").decode(errors="replace")
        except Exception as e:
            output = str(e)
    return render_template_string(PAGE, host=host, output=output)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
