"""
Génère site/assets/data.json à partir de courses/*.md pour le portail Polygone.

À relancer après toute modification des cours ou de la liste des postes :

    pip install markdown
    python3 site/build_data.py
"""
import hashlib
import json
import os
import markdown

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

POSTES = [
    {
        "id": "sqli",
        "flag": "CTF{uN10n_b4s3d_sql1_1s_f34rs0m3}",
        "category": "injection",
        "attack": "Injection SQL — In-Band",
        "difficulty": "normal",
        "app": "L'Échoppe Bavarde",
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
        "id": "sqli-blind-bool",
        "flag": "CTF{bo0l34n_or4cl3_on3_b1t_4t_4_t1m3}",
        "category": "injection",
        "attack": "Injection SQL — Blind Booléenne",
        "difficulty": "normal",
        "app": "Le Forgeron Silencieux",
        "tagline": "Jamais d'erreur, jamais de contenu — juste Disponible ou Indisponible.",
        "port": 5009,
        "points": 150,
        "course": "01b-sqli-blind-boolean.md",
        "diagram": {
            "actors": ["Attaquant", "Le Configurateur", "Base SQLite"],
            "steps": [
                {"type": "arrow", "from": 0, "to": 1, "label": "sku=A100' AND substr(secret,1,1)='C", "bad": True},
                {"type": "arrow", "from": 1, "to": 2, "label": "SELECT available FROM stock WHERE sku='A100' AND ...", "bad": True},
                {"type": "arrow", "from": 2, "to": 1, "label": "1 ligne trouvée (ou aucune)"},
                {"type": "arrow", "from": 1, "to": 0, "label": "\"Disponible\" ou \"Indisponible\" — c'est tout", "bad": True},
                {"type": "note", "at": 0, "label": "répété ~1500 fois pour tout le flag, 1 caractère à la fois", "bad": True},
            ],
        },
    },
    {
        "id": "sqli-blind-time",
        "flag": "CTF{t1m3_b4s3d_bl1nd_p4t13nc3_1s_4_v1rtu3}",
        "category": "injection",
        "attack": "Injection SQL — Blind Temporelle",
        "difficulty": "normal",
        "app": "Le Sablier de l'Alchimiste",
        "tagline": "Réponse toujours identique — seul le délai parle.",
        "port": 5010,
        "points": 200,
        "course": "01c-sqli-blind-time.md",
        "diagram": {
            "actors": ["Attaquant", "Vérificateur de coupon", "Base SQLite"],
            "steps": [
                {"type": "arrow", "from": 0, "to": 1, "label": "code=x' OR CASE WHEN secret[1]='C' THEN SLEEP(2) ELSE 0 END", "bad": True},
                {"type": "arrow", "from": 1, "to": 2, "label": "SELECT discount FROM coupons WHERE code='x' OR ...", "bad": True},
                {"type": "note", "at": 2, "label": "dort 2s si la condition est vraie, répond aussitôt sinon", "bad": True},
                {"type": "arrow", "from": 2, "to": 1, "label": "résultat (jamais utilisé dans la réponse)"},
                {"type": "arrow", "from": 1, "to": 0, "label": "même message, mais 2s plus tard (ou pas)", "bad": True},
            ],
        },
    },
    {
        "id": "sqli-nosql",
        "flag": "CTF{n0sql_0p3r4t0r_1nj3ct10n_byp4ss3d_4uth}",
        "category": "injection",
        "attack": "Injection NoSQL",
        "difficulty": "normal",
        "app": "Le Grimoire Sans Loi",
        "tagline": "MongoDB : envoie un objet là où on attendait une chaîne.",
        "port": 5011,
        "points": 150,
        "course": "01d-sqli-nosql-injection.md",
        "diagram": {
            "actors": ["Attaquant", "API nouvelle génération", "MongoDB"],
            "steps": [
                {"type": "arrow", "from": 0, "to": 1, "label": "{\"username\":\"admin\",\"password\":{\"$ne\":null}}", "bad": True},
                {"type": "arrow", "from": 1, "to": 2, "label": "find_one({username:'admin', password:{$ne:null}})", "bad": True},
                {"type": "note", "at": 2, "label": "\"différent de null\" est toujours vrai ici", "bad": True},
                {"type": "arrow", "from": 2, "to": 1, "label": "document admin renvoyé"},
                {"type": "arrow", "from": 1, "to": 0, "label": "token admin, sans connaître le mot de passe", "bad": True},
            ],
        },
    },
    {
        "id": "xss",
        "flag": "CTF{xss_c00k13_st34l1ng_w0rks}",
        "category": "injection",
        "attack": "Cross-Site Scripting (XSS)",
        "difficulty": "normal",
        "app": "Le Parchemin Partagé",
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
        "flag": "CTF{c0mm4nd_1nj3ct10n_pwn3d}",
        "category": "injection",
        "attack": "Injection de Commande",
        "difficulty": "normal",
        "app": "Le Page aux Ordres",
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
        "flag": "CTF{p4th_tr4v3rs4l_t0_th3_s3cr3t}",
        "category": "acces",
        "attack": "Inclusion de Fichier Local (LFI)",
        "difficulty": "normal",
        "app": "La Bibliothèque Interdite",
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
        "flag": "CTF{ssrf_p1v0t_1nt0_th3_1nt3rn4l_n3tw0rk}",
        "category": "acces",
        "attack": "SSRF (Server-Side Request Forgery)",
        "difficulty": "normal",
        "app": "Le Héraut Naïf",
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
        "flag": "CTF{1d0r_1ds_4r3_n0t_s3cr3ts}",
        "category": "acces",
        "attack": "IDOR (Référence Directe Non Sécurisée)",
        "difficulty": "normal",
        "app": "Le Coffre du Voisin",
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
        "flag": "CTF{n0_r4t3_l1m1t_n0_mercy}",
        "category": "auth",
        "attack": "Brute Force d'Authentification",
        "difficulty": "normal",
        "app": "La Porte sans Verrou",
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
        "flag": "CTF{t4mp3r_my_c00k13_4nd_b3c0m3_4dm1n}",
        "category": "auth",
        "attack": "Attaque de Session",
        "difficulty": "normal",
        "app": "Le Sceau Falsifiable",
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
    {
        "id": "idor-easy",
        "flag": "CTF{1d0r_f4c1l3_n0_4uth_4t_4ll}",
        "category": "acces",
        "attack": "IDOR (Référence Directe Non Sécurisée)",
        "difficulty": "facile",
        "app": "Les Reçus du Marchand",
        "tagline": "Aucune authentification, aucune vérification : juste un numéro à deviner.",
        "port": 5012,
        "points": 75,
        "course": "06b-idor-facile.md",
        "diagram": {
            "actors": ["Attaquant", "Les Reçus du Marchand"],
            "steps": [
                {"type": "arrow", "from": 0, "to": 1, "label": "commande passée -> reçu /recu/5"},
                {"type": "arrow", "from": 0, "to": 1, "label": "GET /recu/1 (numéro au hasard)", "bad": True},
                {"type": "note", "at": 1, "label": "aucune session, aucune vérification -> IDOR pur", "bad": True},
                {"type": "arrow", "from": 1, "to": 0, "label": "reçu #1 renvoyé, flag inclus", "bad": True},
            ],
        },
    },
    {
        "id": "idor-hard",
        "flag": "CTF{b0l4_g3t_r0ut3_f0rg0t_th3_0wn3rsh1p_ch3ck}",
        "category": "acces",
        "attack": "IDOR (Référence Directe Non Sécurisée)",
        "difficulty": "difficile",
        "app": "Le Registre du Chancelier",
        "tagline": "Un UUID imprévisible, mais une route de lecture qui oublie de vérifier le propriétaire.",
        "port": 5013,
        "points": 250,
        "course": "06c-idor-difficile.md",
        "diagram": {
            "actors": ["Attaquant (Alice)", "Le Registre du Chancelier"],
            "steps": [
                {"type": "arrow", "from": 0, "to": 1, "label": "GET /api/annuaire?nom=chancelier (public, sans auth)"},
                {"type": "arrow", "from": 1, "to": 0, "label": "uuid interne du Chancelier renvoyé", "bad": True},
                {"type": "arrow", "from": 0, "to": 1, "label": "GET /api/registre/<uuid> avec le JWT d'Alice", "bad": True},
                {"type": "note", "at": 1, "label": "vérifie le JWT, jamais la propriété", "bad": True},
                {"type": "arrow", "from": 1, "to": 0, "label": "dossier complet du Chancelier, flag inclus", "bad": True},
            ],
        },
    },
    {
        "id": "xss-easy",
        "flag": "CTF{xss_r3fl3ch13_z3ro_f1ltr3_f4c1l3}",
        "category": "injection",
        "attack": "Cross-Site Scripting (XSS)",
        "difficulty": "facile",
        "app": "Le Tableau d'Annonces",
        "tagline": "Un champ de recherche qui répète tout ce qu'on lui envoie, sans jamais l'échapper.",
        "port": 5014,
        "points": 75,
        "course": "02b-xss-facile.md",
        "diagram": {
            "actors": ["Attaquant", "Le Tableau d'Annonces"],
            "steps": [
                {"type": "arrow", "from": 0, "to": 1, "label": "GET /?msg=<script>alert(1)</script>", "bad": True},
                {"type": "note", "at": 1, "label": "msg inséré dans le HTML sans échappement", "bad": True},
                {"type": "arrow", "from": 1, "to": 0, "label": "page renvoyée, script intact", "bad": True},
                {"type": "note", "at": 0, "label": "le navigateur exécute le script", "bad": True},
            ],
        },
    },
    {
        "id": "xss-hard",
        "flag": "CTF{csp_un54f3_1nl1n3_bl4ckl1st_byp4ss3d}",
        "category": "injection",
        "attack": "Cross-Site Scripting (XSS)",
        "difficulty": "difficile",
        "app": "Le Conseil Sous Scellés",
        "tagline": "Une liste noire, une CSP affichée — et ni l'une ni l'autre ne bloque vraiment.",
        "port": 5015,
        "points": 300,
        "course": "02c-xss-difficile.md",
        "diagram": {
            "actors": ["Attaquant", "Le Conseil Sous Scellés", "Bot conseiller"],
            "steps": [
                {"type": "arrow", "from": 0, "to": 1, "label": "pétition avec <input autofocus onfocus=...>", "bad": True},
                {"type": "arrow", "from": 0, "to": 1, "label": "transmet la pétition au Conseil"},
                {"type": "arrow", "from": 1, "to": 2, "label": "le conseiller ouvre la pétition transmise"},
                {"type": "note", "at": 2, "label": "autofocus déclenche onfocus sans interaction", "bad": True},
                {"type": "arrow", "from": 2, "to": 1, "label": "fetch /collect?c=cookie_conseiller", "bad": True},
                {"type": "arrow", "from": 1, "to": 0, "label": "cookie visible sur /leaks", "bad": True},
            ],
        },
    },
    {
        "id": "lfi-easy",
        "flag": "CTF{0s_p4th_j01n_4bs0lut3_p4th_1gn0r3s_b4s3}",
        "category": "acces",
        "attack": "Inclusion de Fichier Local (LFI)",
        "difficulty": "facile",
        "app": "Le Scribe Négligent",
        "tagline": "Un chemin absolu suffit : os.path.join oublie son dossier de base.",
        "port": 5016,
        "points": 75,
        "course": "04b-lfi-facile.md",
        "diagram": {
            "actors": ["Attaquant", "Le Scribe Négligent", "Système de fichiers"],
            "steps": [
                {"type": "arrow", "from": 0, "to": 1, "label": "?livre=/flag.txt", "bad": True},
                {"type": "note", "at": 1, "label": "os.path.join(base, '/flag.txt') -> '/flag.txt'", "bad": True},
                {"type": "arrow", "from": 1, "to": 2, "label": "open('/flag.txt')", "bad": True},
                {"type": "arrow", "from": 2, "to": 1, "label": "contenu de /flag.txt"},
                {"type": "arrow", "from": 1, "to": 0, "label": "flag affiché", "bad": True},
            ],
        },
    },
    {
        "id": "lfi-hard",
        "flag": "CTF{d0ubl3_dot_sl4sh_byp4ss3s_s1ngl3_p4ss_f1lt3r}",
        "category": "acces",
        "attack": "Inclusion de Fichier Local (LFI)",
        "difficulty": "difficile",
        "app": "L'Archiviste Méfiant",
        "tagline": "Un filtre anti-traversal qui ne repasse jamais sur son propre résultat.",
        "port": 5017,
        "points": 275,
        "course": "04c-lfi-difficile.md",
        "diagram": {
            "actors": ["Attaquant", "L'Archiviste Méfiant", "Système de fichiers"],
            "steps": [
                {"type": "arrow", "from": 0, "to": 1, "label": "?doc=....//....//flag.txt", "bad": True},
                {"type": "note", "at": 1, "label": "replace('../','') en une passe -> '../../flag.txt'", "bad": True},
                {"type": "arrow", "from": 1, "to": 2, "label": "open('/app/archives/../../flag.txt')", "bad": True},
                {"type": "arrow", "from": 2, "to": 1, "label": "contenu de /flag.txt"},
                {"type": "arrow", "from": 1, "to": 0, "label": "flag affiché", "bad": True},
            ],
        },
    },
    {
        "id": "ssrf-easy",
        "flag": "CTF{ssrf_f4c1l3_l0c4lh0st_4dm1n_p4n3l}",
        "category": "acces",
        "attack": "SSRF (Server-Side Request Forgery)",
        "difficulty": "facile",
        "app": "Le Portier Distrait",
        "tagline": "127.0.0.1 ne veut jamais dire \"protégé\" — juste \"cette même machine\".",
        "port": 5018,
        "points": 75,
        "course": "05b-ssrf-facile.md",
        "diagram": {
            "actors": ["Attaquant", "Le Portier Distrait", "Panneau admin (127.0.0.1)"],
            "steps": [
                {"type": "arrow", "from": 0, "to": 1, "label": "?url=http://127.0.0.1:5001/admin", "bad": True},
                {"type": "arrow", "from": 1, "to": 2, "label": "requête sortante vers la boucle locale", "bad": True},
                {"type": "note", "at": 2, "label": "pensait être protégé par 127.0.0.1 seul", "bad": True},
                {"type": "arrow", "from": 2, "to": 1, "label": "contenu du panneau admin, flag inclus"},
                {"type": "arrow", "from": 1, "to": 0, "label": "flag affiché", "bad": True},
            ],
        },
    },
    {
        "id": "ssrf-hard",
        "flag": "CTF{bl4ckl1st_f0rg0t_th3_l3g4cy_4l14s}",
        "category": "acces",
        "attack": "SSRF (Server-Side Request Forgery)",
        "difficulty": "difficile",
        "app": "Le Portier Soupçonneux",
        "tagline": "Une liste noire bloque le nom connu du service — pas son alias hérité.",
        "port": 5019,
        "points": 300,
        "course": "05c-ssrf-difficile.md",
        "diagram": {
            "actors": ["Attaquant", "Le Portier Soupçonneux", "Service interne"],
            "steps": [
                {"type": "arrow", "from": 0, "to": 1, "label": "?url=http://ssrf-hard-internal:5000/... (nom bloqué)"},
                {"type": "note", "at": 1, "label": "liste noire : refusé"},
                {"type": "arrow", "from": 0, "to": 1, "label": "?url=http://legacy-api-gateway:5000/internal/flag (alias)", "bad": True},
                {"type": "note", "at": 1, "label": "l'alias ne figure pas dans la liste noire", "bad": True},
                {"type": "arrow", "from": 1, "to": 2, "label": "requête sortante vers le même service, autre nom", "bad": True},
                {"type": "arrow", "from": 2, "to": 1, "label": "flag"},
                {"type": "arrow", "from": 1, "to": 0, "label": "flag affiché", "bad": True},
            ],
        },
    },
]

CATEGORIES = {
    "injection": {"label": "Injection", "color": "#C98A2C", "icon": "🧪"},
    "acces": {"label": "Accès & réseau", "color": "#7FAE9C", "icon": "🗝️"},
    "auth": {"label": "Authentification", "color": "#A97BC9", "icon": "🛡️"},
}

DIFFICULTY = {
    "facile": {"label": "Facile", "color": "#7A9B5C"},
    "normal": {"label": "Normal", "color": "#C98A2C"},
    "difficile": {"label": "Difficile", "color": "#B4432F"},
}


def split_defense(text):
    """Coupe le markdown en (cours, défense) sur le titre '## Défense'."""
    marker = "\n## Défense"
    idx = text.find(marker)
    if idx == -1:
        return text, ""
    return text[:idx], text[idx + 1:]  # +1 saute le \n de tête, garde le ## Défense


def main():
    md = markdown.Markdown(extensions=["fenced_code", "tables", "sane_lists"])
    out = []
    for p in POSTES:
        with open(os.path.join(ROOT, "courses", p["course"]), encoding="utf-8") as f:
            text = f.read()
        lines = text.split("\n")
        if lines and lines[0].startswith("# "):
            lines = lines[1:]  # on rend notre propre titre dans l'UI
        course_md, defense_md = split_defense("\n".join(lines).strip())

        md.reset()
        html = md.convert(course_md.strip())
        md.reset()
        defense_html = md.convert(defense_md.strip()) if defense_md.strip() else ""

        entry = dict(p)
        flag = entry.pop("flag")
        entry["flagHash"] = hashlib.sha256(flag.strip().encode("utf-8")).hexdigest()
        entry["html"] = html
        entry["defenseHtml"] = defense_html
        out.append(entry)

    data = {"categories": CATEGORIES, "difficulty": DIFFICULTY, "postes": out}
    out_path = os.path.join(HERE, "assets", "data.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("écrit", out_path, "(", len(out), "postes )")


if __name__ == "__main__":
    main()
