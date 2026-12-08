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
