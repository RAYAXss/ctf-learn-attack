"""
Génère site/assets/data.json à partir de courses/*.md pour le portail Polygone.

À relancer après toute modification des cours ou de la liste des postes :

    pip install markdown
    python3 site/build_data.py
"""
import json
import os
import markdown

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

POSTES = [
    {
        "id": "sqli",
        "category": "injection",
        "attack": "Injection SQL",
        "app": "La boutique bavarde",
        "tagline": "Un formulaire de connexion qui répète tout ce qu'on lui dit.",
        "port": 5001,
        "points": 100,
        "course": "01-sqli.md",
        "diagram": {
            "actors": ["Attaquant", "Appli boutique", "Base SQLite"],
            "steps": [
                {"type": "arrow", "from": 0, "to": 1, "label": "username: admin' OR '1'='1' --", "bad": True},
                {"type": "arrow", "from": 1, "to": 2, "label": "SELECT ... WHERE username='admin' OR '1'='1' --' ...", "bad": True},
                {"type": "arrow", "from": 2, "to": 1, "label": "renvoie TOUTES les lignes de users"},
                {"type": "arrow", "from": 1, "to": 0, "label": "connecté comme admin, sans mot de passe", "bad": True},
            ],
        },
    },
    {
        "id": "xss",
        "category": "injection",
        "attack": "Cross-Site Scripting",
        "app": "SecurePaste",
        "tagline": "Un pastebin qui exécute ce qu'on y colle.",
        "port": 5002,
        "points": 150,
        "course": "02-xss.md",
        "diagram": {
            "actors": ["Attaquant", "SecurePaste", "Bot admin"],
            "steps": [
                {"type": "arrow", "from": 0, "to": 1, "label": "colle un paste avec <script>...</script>", "bad": True},
                {"type": "arrow", "from": 0, "to": 1, "label": "signale le paste à l'admin"},
                {"type": "arrow", "from": 1, "to": 2, "label": "l'admin ouvre le paste signalé"},
                {"type": "note", "at": 2, "label": "le script s'exécute avec le cookie de l'admin", "bad": True},
                {"type": "arrow", "from": 2, "to": 1, "label": "requête /collect?c=cookie_admin", "bad": True},
                {"type": "arrow", "from": 1, "to": 0, "label": "cookie admin visible sur /leaks", "bad": True},
            ],
        },
    },
    {
        "id": "cmdi",
        "category": "injection",
        "attack": "Injection de commande",
        "app": "Ping Checker",
        "tagline": "Un outil de diagnostic réseau qui diagnostique trop bien.",
        "port": 5003,
        "points": 150,
        "course": "03-command-injection.md",
        "diagram": {
            "actors": ["Attaquant", "Ping Checker", "Shell système"],
            "steps": [
                {"type": "arrow", "from": 0, "to": 1, "label": "host = 8.8.8.8; cat /flag.txt", "bad": True},
                {"type": "arrow", "from": 1, "to": 2, "label": "ping -c 1 8.8.8.8; cat /flag.txt", "bad": True},
                {"type": "note", "at": 2, "label": "le shell exécute LES DEUX commandes", "bad": True},
                {"type": "arrow", "from": 2, "to": 1, "label": "sortie de ping + sortie de cat"},
                {"type": "arrow", "from": 1, "to": 0, "label": "contenu de /flag.txt affiché", "bad": True},
            ],
        },
    },
    {
        "id": "lfi",
        "category": "acces",
        "attack": "Path Traversal / LFI",
        "app": "Portail de documentation",
        "tagline": "Des pages statiques, et tout ce qui se trouve derrière.",
        "port": 5004,
        "points": 100,
        "course": "04-lfi-path-traversal.md",
        "diagram": {
            "actors": ["Attaquant", "Portail doc", "Système de fichiers"],
            "steps": [
                {"type": "arrow", "from": 0, "to": 1, "label": "?page=../secret/flag.txt", "bad": True},
                {"type": "arrow", "from": 1, "to": 2, "label": "open('/app/pages/../secret/flag.txt')", "bad": True},
                {"type": "note", "at": 2, "label": "le chemin remonte hors de /app/pages", "bad": True},
                {"type": "arrow", "from": 2, "to": 1, "label": "contenu de flag.txt"},
                {"type": "arrow", "from": 1, "to": 0, "label": "flag affiché dans la page", "bad": True},
            ],
        },
    },
    {
        "id": "ssrf",
        "category": "acces",
        "attack": "SSRF",
        "app": "Aperçu de lien",
        "tagline": "Le serveur va chercher à votre place, partout où vous voulez.",
        "port": 5005,
        "points": 200,
        "course": "05-ssrf.md",
        "diagram": {
            "actors": ["Attaquant", "Aperçu de lien", "Service interne"],
            "steps": [
                {"type": "arrow", "from": 0, "to": 1, "label": "?url=http://ssrf-internal:5000/internal/flag", "bad": True},
                {"type": "note", "at": 1, "label": "ce serveur, lui, a accès au réseau interne"},
                {"type": "arrow", "from": 1, "to": 2, "label": "requête sortante vers le réseau docker", "bad": True},
                {"type": "arrow", "from": 2, "to": 1, "label": "JSON { flag: ... }"},
                {"type": "arrow", "from": 1, "to": 0, "label": "le flag apparaît dans la réponse", "bad": True},
            ],
        },
    },
    {
        "id": "idor",
        "category": "acces",
        "attack": "IDOR",
        "app": "Réseau Pro",
        "tagline": "Votre profil, et celui de n'importe qui d'autre.",
        "port": 5006,
        "points": 100,
        "course": "06-idor.md",
        "diagram": {
            "actors": ["Attaquant (Alice, id=2)", "API Réseau Pro"],
            "steps": [
                {"type": "arrow", "from": 0, "to": 1, "label": "GET /api/user/2/profile (son propre profil)"},
                {"type": "arrow", "from": 1, "to": 0, "label": "profil d'Alice renvoyé"},
                {"type": "arrow", "from": 0, "to": 1, "label": "GET /api/user/1337/profile (id d'un autre)", "bad": True},
                {"type": "note", "at": 1, "label": "vérifie \"connecté ?\", jamais \"propriétaire ?\"", "bad": True},
                {"type": "arrow", "from": 1, "to": 0, "label": "profil admin renvoyé quand même", "bad": True},
            ],
        },
    },
    {
        "id": "bruteforce",
        "category": "auth",
        "attack": "Brute force d'authentification",
        "app": "Intranet",
        "tagline": "Aucune limite de tentatives. Aucune.",
        "port": 5007,
        "points": 100,
        "course": "07-auth-bruteforce.md",
        "diagram": {
            "actors": ["Attaquant (script)", "Intranet"],
            "steps": [
                {"type": "arrow", "from": 0, "to": 1, "label": "essai #1 : admin / 123456"},
                {"type": "arrow", "from": 1, "to": 0, "label": "\"Mot de passe incorrect\""},
                {"type": "note", "at": 0, "label": "... 86 essais de plus, aucune limite, aucun délai ...", "bad": True},
                {"type": "arrow", "from": 0, "to": 1, "label": "essai #88 : admin / dolphin99", "bad": True},
                {"type": "arrow", "from": 1, "to": 0, "label": "connecté — flag affiché", "bad": True},
            ],
        },
    },
    {
        "id": "session",
        "category": "auth",
        "attack": "Attaques de session",
        "app": "Cookie maison",
        "tagline": "Un rôle stocké côté client, et personne pour le vérifier.",
        "port": 5008,
        "points": 150,
        "course": "08-session-attacks.md",
        "diagram": {
            "actors": ["Attaquant (Alice)", "Cookie maison"],
            "steps": [
                {"type": "arrow", "from": 0, "to": 1, "label": "connexion normale (alice / alicepass123)"},
                {"type": "arrow", "from": 1, "to": 0, "label": "token = base64({\"user\":\"alice\",\"role\":\"user\"})"},
                {"type": "note", "at": 0, "label": "décode, change role en \"admin\", réencode", "bad": True},
                {"type": "arrow", "from": 0, "to": 1, "label": "GET /admin avec le cookie modifié", "bad": True},
                {"type": "note", "at": 1, "label": "aucune signature à vérifier -> accepté", "bad": True},
                {"type": "arrow", "from": 1, "to": 0, "label": "accès admin + flag", "bad": True},
            ],
        },
    },
]

CATEGORIES = {
    "injection": {"label": "Injection", "color": "#E8A33D"},
    "acces": {"label": "Accès & réseau", "color": "#5C9EC9"},
    "auth": {"label": "Authentification", "color": "#9C8FD1"},
}


def main():
    md = markdown.Markdown(extensions=["fenced_code", "tables", "sane_lists"])
    out = []
    for p in POSTES:
        with open(os.path.join(ROOT, "courses", p["course"]), encoding="utf-8") as f:
            text = f.read()
        lines = text.split("\n")
        if lines and lines[0].startswith("# "):
            lines = lines[1:]  # on rend notre propre titre dans l'UI
        md.reset()
        html = md.convert("\n".join(lines).strip())
        entry = dict(p)
        entry["html"] = html
        out.append(entry)

    data = {"categories": CATEGORIES, "postes": out}
    out_path = os.path.join(HERE, "assets", "data.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("écrit", out_path, "(", len(out), "postes )")


if __name__ == "__main__":
    main()
