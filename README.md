# CTF Apprentissage - Attaques Web

Plateforme CTF auto-hébergée, basée sur [CTFd](https://ctfd.io/), avec 11 applications volontairement
vulnérables (dont 4 variantes d'injection SQL : in-band, blind boolean, blind time, NoSQL) et un
portail d'entraînement ("Polygone") : cours détaillé par attaque (résumé, sous-types, schéma de
l'attaque, commandes concrètes), soumission de flag avec score et déblocage d'une section Défense, et
un onglet Actus sécu (flux CISA KEV en direct).

> ⚠️ **Usage local uniquement.** Toutes les applications de ce dépôt sont **volontairement
> vulnérables**. Ne jamais les exposer sur Internet ni sur un réseau partagé : lance-les
> uniquement sur ta machine, en local, pour t'entraîner.

## Ce que ça contient

| # | Attaque | Challenge | Port | Cours |
|---|---|---|---|---|
| 1 | SQLi — In-Band | Boutique bavarde | http://localhost:5001 | `courses/01-sqli.md` |
| 2 | XSS (stocké/réfléchi) | SecurePaste | http://localhost:5002 | `courses/02-xss.md` |
| 3 | Command Injection | Ping Checker | http://localhost:5003 | `courses/03-command-injection.md` |
| 4 | LFI / Path Traversal | Portail de documentation | http://localhost:5004 | `courses/04-lfi-path-traversal.md` |
| 5 | SSRF | Aperçu de lien | http://localhost:5005 | `courses/05-ssrf.md` |
| 6 | IDOR | Réseau Pro | http://localhost:5006 | `courses/06-idor.md` |
| 7 | Brute force d'auth | Intranet | http://localhost:5007 | `courses/07-auth-bruteforce.md` |
| 8 | Attaques de session/cookie | Cookie maison | http://localhost:5008 | `courses/08-session-attacks.md` |
| 9 | SQLi — Blind Boolean | Le Configurateur | http://localhost:5009 | `courses/01b-sqli-blind-boolean.md` |
| 10 | SQLi — Blind Time | Vérificateur de coupon | http://localhost:5010 | `courses/01c-sqli-blind-time.md` |
| 11 | SQLi — NoSQL Injection | API nouvelle génération | http://localhost:5011 | `courses/01d-sqli-nosql-injection.md` |

Chaque challenge a son propre flag, et un service `setup` crée automatiquement le compte admin CTFd
et importe les 11 challenges (catégorie, description, flag) au premier démarrage. Score total du
portail : 1550 points.

Plusieurs challenges (LFI, IDOR, brute force, SSRF public) exposent aussi un `robots.txt` réaliste,
et certains cours (brute force, IDOR, LFI) expliquent ce que présagent les codes HTTP 401/403/404/429
rencontrés pendant la reconnaissance.

## Prérequis

- Docker + Docker Compose (v2, commande `docker compose`).
- ~4 Go de RAM disponibles (CTFd + MariaDB + Redis + 13 petits conteneurs, dont un MongoDB pour le
  challenge NoSQL, + un conteneur avec navigateur headless pour le bot XSS).
- `curl`, et idéalement `sqlmap`, `hydra`, `ffuf` installés sur ta machine pour suivre les cours
  (pas obligatoire pour CTFd lui-même, uniquement pour attaquer les challenges).

## Démarrage

```bash
git clone <url-du-repo>
cd ctf-learn-attacks
docker compose up -d --build
```

Le premier démarrage télécharge/construit les images (peut prendre plusieurs minutes, notamment
l'image Playwright pour le bot XSS). Suis la progression :

```bash
docker compose logs -f setup
```

Une fois que `setup` affiche `Import terminé.`, va sur :

- **Polygone (portail des postes)** : http://localhost:8080 — la page d'entrée : liste des 11 postes
  groupés par catégorie, cours complet pour chacun (résumé, sous-types de l'attaque, schéma de
  séquence, commandes copiables en un clic), soumission de flag avec score global et déblocage de
  la section Défense une fois le flag trouvé, lien direct vers le challenge, indicateur d'état en
  temps réel (poste accessible ou non), et un onglet **Actus sécu** (catalogue CISA KEV en direct :
  vulnérabilités activement exploitées dans la nature).
- **CTFd (scoreboard + challenges)** : http://localhost:8000
  - Compte admin créé automatiquement : `admin@ctf.local` / `ChangeMe123!` (change-le après connexion)
  - Crée-toi un compte joueur normal (bouton "Register") pour soumettre les flags et suivre ton score.
- **Les 11 challenges** : voir le tableau ci-dessus (accès direct, pas besoin d'être connecté à CTFd).
- **Les cours** : dossier `courses/`, un fichier Markdown par attaque (même contenu que sur le portail,
  utile si tu préfères les lire directement dans le dépôt).

## Comment travailler

1. Ouvre le portail (http://localhost:8080), choisis un poste dans l'index à gauche (groupé par
   catégorie : Injection, Accès & réseau, Authentification).
2. Lis le **Résumé** (le principe en 2-3 phrases) et les **Sous-types** de l'attaque, regarde le
   **schéma de l'attaque** (qui parle à qui, et à quelle étape ça dérape), puis clique "Attaquer ce
   poste" pour ouvrir le challenge dans un nouvel onglet.
3. Suis les commandes du cours, dans l'ordre — clique "copier" sur un bloc pour le coller dans ton
   terminal.
4. Une fois le flag trouvé, **colle-le dans l'encart "Soumettre le flag"** du portail : il est vérifié
   localement (hashé dans ton navigateur, jamais envoyé en clair nulle part) et, s'il est correct,
   crédite les points du poste à ton score et débloque la section **Défense** — comment corriger
   cette vulnérabilité précisément sur ce challenge.
5. Tu peux aussi soumettre le même flag dans CTFd (http://localhost:8000) si tu veux un scoreboard
   partagé entre plusieurs joueurs ; les deux sont indépendants (le score du portail est local à ton
   navigateur, via `localStorage`).
6. Onglet **Actus sécu** du portail : liste en direct des vulnérabilités du catalogue CISA KEV
   (activement exploitées dans la nature). Si le flux est injoignable, le portail l'indique clairement
   plutôt que d'afficher de fausses actus.

## Arrêter / réinitialiser

```bash
docker compose down            # arrête tout, garde les données (scores, etc.)
docker compose down -v         # arrête tout ET supprime les volumes (repart à zéro, ré-importe les challenges)
```

## Structure du dépôt

```
docker-compose.yml       # orchestration : portail + CTFd + MariaDB + Redis + 11 challenges + MongoDB + bot XSS + news-api + import auto
site/                    # portail "Polygone" (page d'accueil statique, servie par nginx sur :8080)
  index.html
  nginx.conf             # sert site/ et proxifie /api/ vers news-api (même origine, pas de CORS)
  build_data.py          # génère assets/data.json à partir de courses/*.md (résumé/sous-types/défense
                          # séparés, flagHash SHA-256, schéma) — à relancer si tu modifies un cours
  assets/                # css, js, polices auto-hébergées, data.json
courses/                 # 1 cheatsheet Markdown par attaque (résumé, sous-types, commandes, défense)
news-api/                # micro-service Flask : flux CISA KEV normalisé pour l'onglet Actus sécu
challenges/
  sqli/                  # boutique vulnérable à l'injection SQL (in-band)
  sqli-blind-bool/       # configurateur vulnérable au SQLi blind boolean-based
  sqli-blind-time/       # vérificateur de coupon vulnérable au SQLi blind time-based
  sqli-nosql/            # API MongoDB vulnérable à l'injection d'opérateur NoSQL ($ne)
  xss/                   # pastebin (XSS stocké/réfléchi) + bot admin Playwright qui se fait voler un cookie
  cmdi/                  # ping checker vulnérable à l'injection de commande
  lfi/                   # portail de pages vulnérable au path traversal
  ssrf-public/           # app publique avec un "aperçu de lien" (SSRF)
  ssrf-internal/         # service interne non exposé au host, cible du pivot SSRF
  idor/                  # mini réseau social, IDOR sur /api/user/<id>/profile
  bruteforce/            # login sans rate-limit + wordlist.txt fournie
  session/               # cookie de session non signé, modifiable côté client
setup/                   # script qui configure CTFd et importe les 11 challenges via son API
```

## Ajouter un challenge

1. Crée `challenges/<nom>/` avec un `Dockerfile` + ton code (voir les challenges existants comme
   modèle : app Flask minimale, flag en variable d'environnement ou fichier).
2. Ajoute le service dans `docker-compose.yml` avec un nouveau port host.
3. Ajoute une entrée dans `setup/challenges.json` (name, category, value, flag, description).
4. Écris le cours correspondant dans `courses/` : titre, **## Résumé**, **## Sous-types**, puis les
   étapes d'exploitation, et termine par **## Défense** (c'est cette dernière section qui est coupée
   automatiquement et affichée seulement après un flag correct — garde bien ce titre exact).
5. Ajoute le poste dans `site/build_data.py` (liste `POSTES` : id, catégorie, nom d'attaque, app,
   tagline, port, points, fichier de cours, **flag** en clair — utilisé uniquement au build pour
   calculer son hash SHA-256, jamais écrit dans `data.json` — et un **diagram** décrivant le schéma
   de séquence : `actors` + `steps` de type `arrow` ou `note`, voir les postes existants comme modèle).
6. Régénère le portail : `pip install markdown && python3 site/build_data.py`.
7. `docker compose up -d --build` puis `docker compose run --rm setup` pour réimporter CTFd.

## Sécurité — pourquoi c'est sûr de faire ça en local

- Chaque challenge tourne dans son propre conteneur, isolé.
- Le service `ssrf-internal` n'a volontairement **aucun port publié** vers le host : il n'est
  joignable que depuis le réseau docker interne, exactement comme un vrai service d'administration.
- Les vulnérabilités sont concentrées dans du code applicatif jetable (ces petites apps Flask),
  jamais dans CTFd lui-même.
- Ne modifie pas `docker-compose.yml` pour exposer ces services au-delà de `localhost`/ton réseau
  local — ce sont des cibles d'entraînement, pas des applications à durcir pour la prod.
- La vérification de flag est **100% côté client** (SHA-256 du texte saisi, comparé à un hash stocké
  dans `data.json`) : aucun flag n'est jamais envoyé à un serveur, le score vit uniquement dans le
  `localStorage` de ton navigateur. Vider le cache du site remet donc ta progression à zéro.

## Le flux Actus sécu (`news-api`)

- Source : le catalogue public [CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog)
  (vulnérabilités confirmées comme activement exploitées), rafraîchi côté serveur toutes les heures.
- Le service ne fabrique jamais de fausses actus : s'il ne peut pas joindre CISA, il sert le dernier
  résultat qu'il a réellement obtenu (avec son horodatage réel), ou renvoie une liste vide accompagnée
  d'un message d'erreur explicite — jamais de contenu inventé présenté comme réel.
- `site/nginx.conf` proxifie `/api/` vers `news-api` en interne : le navigateur ne parle qu'au
  portail, jamais directement à `news-api` (pas de port publié, pas de CORS à gérer).
