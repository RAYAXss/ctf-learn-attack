"""Quête "Le Page aux Ordres" -- injection de commande (Ping Checker).

Le dépôt d'origine exécute un vrai `ping` via `shell=True` dans un conteneur
jetable. Adaptation CHRONOS (obligatoire, pas de conteneur ici) : comme pour
la quête "L'Écho de la Commande" de l'intranet VulnCorp, le shell est
SIMULÉ -- aucune commande n'est réellement exécutée sur la machine qui
héberge CHRONOS. Le comportement observable (séparateurs, cat /flag.txt)
reste fidèle à un vrai shell Linux.
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flask import Flask, render_template_string, request  # noqa: E402

from challenges_data import wrapped  # noqa: E402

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

FAKE_FILES = ["flag.txt", "index.php", "ping.sh"]


def fake_shell(cmd):
    parts = cmd.split()
    if not parts:
        return ""
    prog, args = parts[0], parts[1:]
    if prog in ("ls", "dir"):
        return "\n".join(FAKE_FILES)
    if prog in ("cat", "type", "more", "less", "head", "tail"):
        out = []
        for a in args or ["(stdin)"]:
            if a.lstrip("./") == "flag.txt":
                out.append(wrapped("p_cmdi"))
            elif a.lstrip("./") in FAKE_FILES:
                out.append(f"[contenu de {a} : rien d'intéressant]")
            else:
                out.append(f"{prog}: {a}: No such file or directory")
        return "\n".join(out)
    if prog == "whoami":
        return "www-data"
    if prog == "id":
        return "uid=33(www-data) gid=33(www-data) groups=33(www-data)"
    if prog == "pwd":
        return "/app"
    if prog == "echo":
        return " ".join(args)
    if prog == "uname":
        return "Linux polygone 6.1.0 x86_64 GNU/Linux"
    return f"sh: 1: {prog}: not found"


def fake_ping(host):
    host = host.strip()
    if not host:
        return "ping: usage error: Destination address required"
    if re.fullmatch(r"[\w.\-]+", host):
        return (
            f"PING {host} 56(84) bytes of data.\n64 bytes from {host}: icmp_seq=1 ttl=64 time=0.038 ms\n\n"
            f"--- {host} ping statistics ---\n1 packets transmitted, 1 received, 0% packet loss"
        )
    return f"ping: {host}: Name or service not known"


@app.route("/", methods=["GET", "POST"])
def index():
    host = ""
    output = ""
    if request.method == "POST":
        host = request.form.get("host", "")
        # Simulation de : subprocess.check_output("ping -c 1 " + host, shell=True)
        segments = re.split(r"\s*(?:;|&&|\|\||\||&|\n)\s*", host)
        lines = [fake_ping(segments[0])] + [fake_shell(s) for s in segments[1:] if s.strip()]
        output = "\n".join(l for l in lines if l)
    return render_template_string(PAGE, host=host, output=output)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5003, debug=False)
