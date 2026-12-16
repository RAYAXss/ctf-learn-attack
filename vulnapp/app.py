"""Clairières d'Elyndor — volontairement vulnérable, cible des quêtes Web/Fichiers de CHRONOS.
Visuellement : la lisière de la forêt par laquelle on entre dans les cinq premiers royaumes
d'Elyndor (forêt des elfes, forges naines, ponts du troll, camp des orcs, archives humaines).

NE JAMAIS l'exposer sur un réseau : elle écoute uniquement sur 127.0.0.1.
Garde-fous : la traversée de répertoires reste confinée à vulnapp/files/,
l'injection de commande est simulée (aucune commande réelle n'est exécutée),
l'injection SQL vise une base SQLite jetable en mémoire.

Chaque flag révélé ici est encodé en Base64 (voir challenges_data.b64) : le joueur
doit décoder lui-même pour lire `CHRONOS{...}` en clair.
"""

import os
import re
import sqlite3
import sys

from flask import Flask, Response, make_response, request
from markupsafe import escape

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from challenges_data import FLAGS, b64, wrapped  # noqa: E402

# Seules ces trois quêtes (les plus faciles, I — Forêt des Elfes) gardent une
# couche de Base64 par-dessus leur flag : juste assez pour apprendre à
# reconnaître et décoder cet encodage une fois. Toutes les autres affichent
# le flag en clair -- la difficulté est dans l'exploitation, pas dans un
# décodage répété à chaque quête.
B64_KEYS = {"source", "robots", "headers"}


def reveal(key):
    """Le flag affiché au joueur pour `key` : encodé en Base64 pour les
    quêtes de reconnaissance les plus faciles, en clair pour toutes les autres."""
    return b64(key) if key in B64_KEYS else wrapped(key)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILES_DIR = os.path.join(BASE_DIR, "files")
PUBLIC_DIR = os.path.join(FILES_DIR, "public")
JS_PASSWORD = "letmein2024"

# Le fichier secret est (ré)écrit au démarrage depuis challenges_data : une seule source pour le flag.
os.makedirs(os.path.join(FILES_DIR, "secret"), exist_ok=True)
with open(os.path.join(FILES_DIR, "secret", "flag.txt"), "w", encoding="utf-8") as _f:
    _f.write(
        "Document ARCANE — niveau d'habilitation requis : Administrateur\n\n"
        f"{reveal('traversal')}\n"
    )

app = Flask(__name__)


# ---------------------------------------------------------------- mise en page
# Thème "forêt majestueuse d'Elyndor" : cohérent avec le reste de CHRONOS (CTFd)
# sans dupliquer tout son CSS — cette appli reste un intranet cible, pas la vitrine.
CSS = """
:root{--bg:#131d10;--panel:#1d2b18;--panel2:#162010;--line:#3a5230;--text:#eef3e2;--muted:#a9c296;
--accent:#8fc76a;--accent-dim:#223a1c;--bad:#c0514a;--bad-dim:#3a1a17;--canopy:#0e160b;--radius:10px}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;min-height:100vh;display:flex;flex-direction:column;
background:
  radial-gradient(900px 260px at 15% 0%, rgba(143,199,106,.08), transparent 60%),
  radial-gradient(900px 260px at 85% 0%, rgba(143,199,106,.06), transparent 60%),
  repeating-linear-gradient(90deg,rgba(0,0,0,.10) 0 3px,transparent 3px 42px),
  radial-gradient(1200px 500px at 50% -200px,#243a1c 0%,transparent 70%),var(--bg);
color:var(--text);font:16px/1.65 Georgia,"Times New Roman",serif;position:relative}
body::before{
  content:"";position:fixed;top:0;left:0;right:0;height:46px;z-index:1;pointer-events:none;opacity:.6;
  background:
    linear-gradient(135deg, var(--canopy) 25%, transparent 25.5%) 0 0/28px 28px,
    linear-gradient(225deg, var(--canopy) 25%, transparent 25.5%) 0 0/28px 28px,
    linear-gradient(180deg, rgba(14,22,11,.6), transparent);
}
.mote{position:fixed;bottom:-10px;z-index:0;pointer-events:none;border-radius:50%;
  background:radial-gradient(circle, rgba(143,199,106,.9), rgba(143,199,106,0) 70%);
  animation:rise linear infinite}
@keyframes rise{0%{transform:translate(0,0) scale(.6);opacity:0}10%{opacity:.75}90%{opacity:.4}
  100%{transform:translate(var(--drift,10px),-110vh) scale(1);opacity:0}}
a{color:var(--accent)}
header{border-bottom:2px solid var(--line);background:rgba(19,29,16,.88);backdrop-filter:blur(6px);position:relative;z-index:2}
.bar{max-width:980px;margin:0 auto;padding:14px 16px;display:flex;align-items:center;justify-content:space-between;gap:12px}
.logo{color:var(--text);text-decoration:none;font-weight:800;letter-spacing:.5px}.logo span{color:var(--accent)}
.nav{display:flex;gap:8px;flex-wrap:wrap}
.nav a{color:var(--muted);text-decoration:none;font-size:.9rem;padding:6px 12px;border:1px solid var(--line);border-radius:999px}
.nav a:hover{color:var(--text);border-color:var(--accent)}
main{position:relative;z-index:2;flex:1;width:100%;max-width:760px;margin:0 auto;padding:56px 16px 64px;text-align:center}
h1{font-size:clamp(1.6rem,4vw,2.3rem);line-height:1.2;margin:0 0 10px;letter-spacing:-.3px}
p.lead{color:var(--muted);margin:0 auto 28px;max-width:560px;font-size:1.05rem}
.card{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:22px 24px;
margin:18px auto;max-width:560px;box-shadow:0 10px 30px rgba(0,0,0,.35)}
form.card{text-align:left;max-width:460px}
label{display:block;font-size:.9rem;color:var(--muted);font-weight:600}
input,button{font:inherit;padding:11px 14px;border-radius:8px;border:1px solid var(--line);background:var(--panel2);color:var(--text)}
input{width:100%;margin:6px 0 16px}input:focus{border-color:var(--accent);outline:none}
button{width:100%;background:var(--accent);color:#241706;font-weight:800;border:0;cursor:pointer;transition:filter .15s}
button:hover{filter:brightness(1.1)}
button:focus-visible,input:focus-visible,a:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
code,pre{font-family:ui-monospace,Consolas,monospace;font-size:.92em}
code{background:var(--panel2);border:1px solid var(--line);border-radius:6px;padding:1px 6px}
pre{text-align:left;max-width:560px;margin:14px auto;background:#140d08;border:1px solid var(--line);border-radius:10px;
padding:14px 16px;overflow-x:auto;white-space:pre-wrap;word-break:break-word}
.flagbox{border-color:var(--accent);background:var(--accent-dim);font-family:ui-monospace,Consolas,monospace;
font-size:1.05rem;word-break:break-all}.flagbox strong{display:block;font-family:Georgia,serif;margin-bottom:6px}
.flagbox small{display:block;margin-top:8px;font-family:Georgia,serif;color:var(--muted);font-size:.85rem}
.err{border-color:var(--bad);background:var(--bad-dim);color:#ffd4d1}.muted{color:var(--muted)}
.card ul{list-style:none;padding:0;margin:0}.card li{padding:4px 0}
.profile{text-align:left}.profile dt{color:var(--muted);font-size:.85rem}.profile dd{margin:0 0 10px}
.tip{margin-top:28px;font-size:.9rem;color:var(--muted)}
footer{text-align:center;color:var(--muted);font-size:.8rem;padding:18px 16px;border-top:1px solid var(--line)}
@media (max-width:480px){main{padding-top:36px}.nav a.hide-sm{display:none}}
"""

PARTICLES_SCRIPT = """<script>
(function(){
  "use strict";
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  for (var i = 0; i < 14; i++) {
    var m = document.createElement("span");
    m.className = "mote";
    var size = 2 + Math.random() * 3;
    m.style.width = size + "px"; m.style.height = size + "px";
    m.style.left = Math.random() * 100 + "vw";
    m.style.setProperty("--drift", (Math.random() * 60 - 30) + "px");
    m.style.animationDuration = (10 + Math.random() * 14) + "s";
    m.style.animationDelay = (Math.random() * 14) + "s";
    document.body.appendChild(m);
  }
})();
</script>"""


def page(title, body, extra_head=""):
    return f"""<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} - Elyndor</title><style>{CSS}</style>{extra_head}</head><body>
<header><div class="bar"><a class="logo" href="/">Elyndor<span>_</span></a>
<nav class="nav"><a href="/">La lisière de la forêt</a></nav></div></header>
<main>{body}</main>
<footer>Royaume d'entraînement volontairement vulnérable. Ne reproduis jamais ça sur un vrai site.</footer>
{PARTICLES_SCRIPT}
</body></html>"""


def flag_box(key, message="Bravo !"):
    if key in B64_KEYS:
        return (
            f'<div class="card flagbox" role="status"><strong>{message}</strong>{b64(key)}'
            f'<small>Ce flag est encodé en Base64. Décode-le (CyberChef, <code>base64 -d</code>, '
            f'<code>atob()</code>) pour lire le flag en clair.</small></div>'
        )
    return f'<div class="card flagbox" role="status"><strong>{message}</strong>{wrapped(key)}</div>'


@app.after_request
def no_cache(resp):
    resp.headers["Cache-Control"] = "no-store"
    return resp


# ---------------------------------------------------------------- accueil
@app.route("/")
def index():
    # Page de garde pure : AUCUN lien vers les cibles (ce serait trivialiser la
    # reconnaissance). Chaque quête donne déjà sa propre URL cible dans son
    # énoncé CTFd ; cette page ne fait que planter le décor.
    body = """<h1>Elyndor</h1>
<p class="lead">On raconte que le Titan Chronos a vu les royaumes se fracturer en une nuit.
La forêt des elfes a avalé ses propres sentiers. Les nains ont muré leurs forges. Un troll
s'est installé sur chaque pont et a cessé de poser des questions. Les orcs se sont querellés
jusqu'à l'oubli de leurs propres ordres. Les humains ont scellé leurs archives et perdu la clé
dans leurs propres rayonnages.</p>
<p class="lead">Ce que tu vois ici n'est que la lisière — le premier souffle d'Elyndor. Elle ne
te montrera rien de plus que ce que tu sauras lui demander. Un voyageur attentif commence
toujours par lire ce qu'un site accepte de dire de lui-même avant même qu'on le lui demande.</p>
<div class="card muted">Ce monde ne mène nulle part d'autre. Chaque sentier que tu empruntes,
il te faudra le trouver toi-même.</div>"""
    return page("Elyndor", body)


# ---------------------------------------------------------------- 1. code source
@app.route("/lab/source")
def lab_source():
    body = f"""<h1>Le Message de l'Éclaireuse Elfe</h1>
<p class="lead">Avant-poste de la forêt des elfes. Rien à voir ici... en apparence.</p>
<div class="card">L'avant-poste est fermé pour la saison. Revenez plus tard !</div>
<!-- TODO (Sylvarel) : retirer avant la mise en prod !! flag de test (base64) : {b64('source')} -->"""
    return page("Avant-poste fermé", body)


# ---------------------------------------------------------------- 2. robots.txt
@app.route("/robots.txt")
def robots():
    txt = "User-agent: *\nDisallow: /zone-secrete-x7/\nDisallow: /admin-backup/\n"
    return Response(txt, mimetype="text/plain")


@app.route("/zone-secrete-x7/")
def secret_zone():
    body = "<h1>Zone secrète</h1><p class=\"lead\">Les robots ne devaient pas venir ici. Toi non plus.</p>" + flag_box("robots")
    return page("Zone secrète", body)


@app.route("/admin-backup/")
def admin_backup():
    return page("Sauvegardes", "<h1>Sauvegardes</h1><div class=\"card\">Dossier vide. Fausse piste !</div>")


# ---------------------------------------------------------------- 3. en-têtes
@app.route("/lab/headers")
def lab_headers():
    body = """<h1>Le Murmure des Feuilles</h1>
<p class="lead">Cette clairière n'a rien à afficher.</p><div class="card muted">...</div>"""
    resp = make_response(page("Clairière silencieuse", body))
    resp.headers["X-Flag"] = b64("headers")
    resp.headers["X-Powered-By"] = "Elyndor-Framework/0.1-beta"
    return resp


# ---------------------------------------------------------------- 4. login JS
@app.route("/lab/js-login")
def lab_js_login():
    script = f"""<script>
function verifier(e) {{
  e.preventDefault();
  var pwd = document.getElementById('pwd').value;
  // Vérification rapide côté navigateur (plus besoin de déranger le serveur !)
  if (pwd === "{JS_PASSWORD}") {{
    fetch('/lab/js-login/secret?pwd=' + encodeURIComponent(pwd))
      .then(function (r) {{ return r.text(); }})
      .then(function (t) {{ document.getElementById('out').innerHTML = t; }});
  }} else {{
    document.getElementById('out').innerHTML = '<div class="card err">Mot de passe incorrect.</div>';
  }}
}}
</script>"""
    body = f"""<h1>Le Forgeron Naïf</h1><p class="lead">Accès réservé à la forge. Entre le mot de passe.</p>
<form class="card" onsubmit="verifier(event)"><label for="pwd">Mot de passe</label>
<input id="pwd" type="password" autocomplete="off"><button type="submit">Entrer</button></form>
<div id="out" aria-live="polite"></div>"""
    return page("La forge naine", body, script)


@app.route("/lab/js-login/secret")
def lab_js_login_secret():
    if request.args.get("pwd") == JS_PASSWORD:
        return flag_box("jslogin", "Accès autorisé.")
    return '<div class="card err">Accès refusé.</div>', 403


# ---------------------------------------------------------------- 5. cookie
@app.route("/lab/cookie")
def lab_cookie():
    role = request.cookies.get("role")
    if role is None:
        role = "guest"
    if role == "admin":
        content = flag_box("cookie", "Bienvenue, administrateur.")
    else:
        content = f"""<div class="card">Connecté en tant que : <code>{escape(role)}</code><br>
<span class="muted">Le secret est réservé au rôle <code>admin</code>.</span></div>"""
    body = f"<h1>L'Apprenti Devenu Maître-Forgeron</h1><p class=\"lead\">Panneau de la forge naine.</p>{content}"
    resp = make_response(page("Panneau de la forge", body))
    if "role" not in request.cookies:
        resp.set_cookie("role", "guest", samesite="Lax")
    return resp


# ---------------------------------------------------------------- 6. IDOR
PROFILES = {
    1: ("admin", "Administrateur système", f"Ne pas oublier : {reveal('idor')}"),
    2: ("marie", "Comptable", "Réunion budget jeudi 14h."),
    3: ("stagiaire", "Stagiaire", "Penser à faire le café."),
}


@app.route("/lab/idor/profile")
def lab_idor():
    try:
        pid = int(request.args.get("id", "3"))
    except ValueError:
        pid = -1
    prof = PROFILES.get(pid)
    if prof is None:
        content = '<div class="card err">Profil introuvable.</div>'
    else:
        name, role, notes = prof
        extra = flag_box("idor", "Profil d'un autre utilisateur !") if pid == 1 else ""
        content = f"""<div class="card"><dl class="profile"><dt>Utilisateur</dt><dd>{name}</dd>
<dt>Poste</dt><dd>{role}</dd><dt>Notes privées</dt><dd>{notes}</dd></dl></div>{extra}"""
    body = f"""<h1>Le Registre du Voyageur Voisin</h1>
<p class="lead">Connecté en tant que <code>stagiaire</code> (id 3) au péage du pont du troll.</p>{content}"""
    return page("Registre du péage", body)


# ---------------------------------------------------------------- 7. SQLi
def sqli_db():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE users (id INTEGER, username TEXT, password TEXT)")
    db.executemany(
        "INSERT INTO users VALUES (?,?,?)",
        [(1, "admin", "Zr7#kQ!p9vLx2&Wm"), (2, "marie", "soleil2023"), (3, "stagiaire", "cafe")],
    )
    return db


@app.route("/lab/sqli", methods=["GET", "POST"])
def lab_sqli():
    result = ""
    query_html = ""
    user = request.form.get("username", "")
    pwd = request.form.get("password", "")
    if request.method == "POST":
        # VULNÉRABLE : concaténation directe des saisies dans la requête.
        query = f"SELECT * FROM users WHERE username = '{user}' AND password = '{pwd}'"
        query_html = f'<p class="muted">Requête exécutée :</p><pre>{escape(query)}</pre>'
        try:
            row = sqli_db().execute(query).fetchone()
        except sqlite3.Error as e:
            result = f'<div class="card err">Erreur SQL : {escape(str(e))}</div>'
        else:
            if row is None:
                result = '<div class="card err">Identifiants incorrects.</div>'
            elif row[1] == "admin":
                result = flag_box("sqli", "Connecté en tant que admin !")
            else:
                result = f'<div class="card">Connecté en tant que <code>{escape(row[1])}</code>. Mais c\'est <code>admin</code> que tu veux.</div>'
    body = f"""<h1>Le Portail du Camp Orc</h1><p class="lead">Portail d'authentification du camp orc.</p>
<form class="card" method="post"><label for="u">Nom d'utilisateur</label>
<input id="u" name="username" value="{escape(user)}" autocomplete="off">
<label for="p">Mot de passe</label><input id="p" name="password" type="text" autocomplete="off">
<button type="submit">Se connecter</button></form>{query_html}{result}"""
    return page("Le portail du camp orc", body)


# ---------------------------------------------------------------- 8. XSS
XSS_PATTERN = re.compile(r"<\s*script|<[^>]+\son\w+\s*=|javascript:", re.IGNORECASE)


@app.route("/lab/xss")
def lab_xss():
    q = request.args.get("q", "")
    result = ""
    if q:
        # VULNÉRABLE : q est réinséré dans le HTML sans échappement.
        result = f'<div class="card">Résultats pour : {q}<br><span class="muted">Aucun résultat.</span></div>'
        if XSS_PATTERN.search(q):
            result += flag_box("xss", "Code JavaScript injecté dans la page !")
    body = f"""<h1>Le Miroir Enchanté</h1><p class="lead">Interroge le miroir de divination du camp orc.</p>
<form class="card" method="get"><label for="q">Recherche</label>
<input id="q" name="q" autocomplete="off"><button type="submit">Chercher</button></form>{result}"""
    resp = make_response(page("Recherche", body))
    resp.headers["X-XSS-Protection"] = "0"
    return resp


# ---------------------------------------------------------------- 9. path traversal
@app.route("/lab/traversal/view")
def lab_traversal():
    name = request.args.get("file", "bienvenue.txt")
    # VULNÉRABLE : le nom fourni est concaténé au dossier public sans contrôle.
    path = os.path.realpath(os.path.join(PUBLIC_DIR, name))
    # Garde-fou de l'atelier (pas du challenge) : on ne sort jamais de vulnapp/files/.
    if not path.startswith(os.path.realpath(FILES_DIR) + os.sep):
        content = '<div class="card err">Hors du terrain de jeu : reste dans le dossier <code>files/</code>.</div>'
    elif not os.path.isfile(path):
        content = f'<div class="card err">Fichier introuvable : <code>{escape(name)}</code></div>'
    else:
        with open(path, encoding="utf-8") as f:
            content = f'<pre>{escape(f.read())}</pre>'
    docs = "".join(
        f'<li><a href="?file={n}">{n}</a></li>' for n in sorted(os.listdir(PUBLIC_DIR))
    )
    body = f"""<h1>Les Archives Interdites</h1><p class="lead">Visionneuse de fichiers de l'archive humaine, dossier <code>files/public/</code>.</p>
<div class="card"><ul>{docs}</ul></div><p class="muted">Fichier : <code>{escape(name)}</code></p>{content}"""
    return page("Documents", body)


# ---------------------------------------------------------------- 10. command injection (simulée)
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
                out.append(reveal("cmdi"))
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
        return "/var/www/ping-tool"
    if prog == "echo":
        return " ".join(args)
    if prog == "uname":
        return "Linux vulncorp 5.15.0 x86_64 GNU/Linux"
    return f"sh: 1: {prog}: not found"


def fake_ping(host):
    host = host.strip()
    if not host:
        return "ping: usage error: Destination address required"
    if re.fullmatch(r"[\w.\-]+", host):
        return (
            f"PING {host} 56(84) bytes of data.\n64 bytes from {host}: icmp_seq=1 ttl=64 time=0.042 ms\n\n"
            f"--- {host} ping statistics ---\n1 packets transmitted, 1 received, 0% packet loss"
        )
    return f"ping: {host}: Name or service not known"


@app.route("/lab/cmd", methods=["GET", "POST"])
def lab_cmd():
    host = request.form.get("host", "")
    output = ""
    if request.method == "POST":
        # Simulation de : os.system("ping -c 1 " + host)
        segments = re.split(r"\s*(?:;|&&|\|\||\||&|\n)\s*", host)
        lines = [fake_ping(segments[0])] + [fake_shell(s) for s in segments[1:] if s.strip()]
        out_text = "\n".join(l for l in lines if l)
        output = f'<p class="muted">Commande : <code>ping -c 1 {escape(host)}</code></p><pre>{escape(out_text)}</pre>'
        if reveal("cmdi") in out_text:
            output += flag_box("cmdi", "Commande injectée !")
    body = f"""<h1>Le Cri de Guerre Orc</h1><p class="lead">Outil de guet du camp orc : teste la connectivité d'un serveur.</p>
<form class="card" method="post"><label for="h">Adresse IP ou nom d'hôte</label>
<input id="h" name="host" value="{escape(host)}" placeholder="127.0.0.1" autocomplete="off">
<button type="submit">Ping</button></form>{output}"""
    return page("Le cri de guerre orc", body)


if __name__ == "__main__":
    # 127.0.0.1 uniquement et debug désactivé (pas de traceback qui fuit le code).
    app.run(host="127.0.0.1", port=5000, debug=False)
