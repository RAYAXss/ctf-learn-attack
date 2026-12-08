# CTF Apprentissage - Attaques Web

Plateforme CTF auto-hébergée, basée sur [CTFd](https://ctfd.io/), avec 8 applications volontairement
vulnérables (une par attaque) et un cours rapide par attaque (explication + commandes concrètes).

> ⚠️ **Usage local uniquement.** Toutes les applications de ce dépôt sont **volontairement
> vulnérables**. Ne jamais les exposer sur Internet ni sur un réseau partagé : lance-les
> uniquement sur ta machine, en local, pour t'entraîner.

## Ce que ça contient

| # | Attaque | Challenge | Port | Cours |
|---|---|---|---|---|
| 1 | SQL Injection | Boutique bavarde | http://localhost:5001 | `courses/01-sqli.md` |
| 2 | XSS (stocké/réfléchi) | SecurePaste | http://localhost:5002 | `courses/02-xss.md` |
| 3 | Command Injection | Ping Checker | http://localhost:5003 | `courses/03-command-injection.md` |
| 4 | LFI / Path Traversal | Portail de documentation | http://localhost:5004 | `courses/04-lfi-path-traversal.md` |
| 5 | SSRF | Aperçu de lien | http://localhost:5005 | `courses/05-ssrf.md` |
| 6 | IDOR | Réseau Pro | http://localhost:5006 | `courses/06-idor.md` |
| 7 | Brute force d'auth | Intranet | http://localhost:5007 | `courses/07-auth-bruteforce.md` |
| 8 | Attaques de session/cookie | Cookie maison | http://localhost:5008 | `courses/08-session-attacks.md` |

Chaque challenge a son propre flag, et un service `setup` crée automatiquement le compte admin CTFd
et importe les 8 challenges (catégorie, description, flag) au premier démarrage.

## Prérequis

- Docker + Docker Compose (v2, commande `docker compose`).
- ~4 Go de RAM disponibles (CTFd + MariaDB + Redis + 10 petits conteneurs + un conteneur avec
  navigateur headless pour le bot XSS).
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

- **CTFd (scoreboard + challenges)** : http://localhost:8000
  - Compte admin créé automatiquement : `admin@ctf.local` / `ChangeMe123!` (change-le après connexion)
  - Crée-toi un compte joueur normal (bouton "Register") pour soumettre les flags et suivre ton score.
- **Les 8 challenges** : voir le tableau ci-dessus (accès direct, pas besoin d'être connecté à CTFd).
- **Les cours** : dossier `courses/`, un fichier Markdown par attaque — à lire avant ou pendant
  chaque challenge, ils contiennent les commandes prêtes à copier-coller.

## Comment travailler

1. Ouvre le cours de l'attaque (`courses/0X-....md`) : il explique le principe en 2-3 phrases puis
   donne les commandes à essayer, dans l'ordre, directement adaptées au challenge.
2. Attaque le challenge correspondant (URL dans le tableau).
3. Une fois le flag trouvé, soumets-le dans CTFd (http://localhost:8000) sur le challenge correspondant
   pour valider et suivre ton score.

## Arrêter / réinitialiser

```bash
docker compose down            # arrête tout, garde les données (scores, etc.)
docker compose down -v         # arrête tout ET supprime les volumes (repart à zéro, ré-importe les challenges)
```

## Structure du dépôt

```
docker-compose.yml       # orchestration : CTFd + MariaDB + Redis + 8 challenges + bot XSS + import auto
courses/                 # 1 cheatsheet Markdown par attaque (théorie courte + commandes)
challenges/
  sqli/                  # boutique vulnérable à l'injection SQL
  xss/                   # pastebin (XSS stocké/réfléchi) + bot admin Playwright qui se fait voler un cookie
  cmdi/                  # ping checker vulnérable à l'injection de commande
  lfi/                   # portail de pages vulnérable au path traversal
  ssrf-public/           # app publique avec un "aperçu de lien" (SSRF)
  ssrf-internal/         # service interne non exposé au host, cible du pivot SSRF
  idor/                  # mini réseau social, IDOR sur /api/user/<id>/profile
  bruteforce/            # login sans rate-limit + wordlist.txt fournie
  session/               # cookie de session non signé, modifiable côté client
setup/                   # script qui configure CTFd et importe les 8 challenges via son API
```

## Ajouter un challenge

1. Crée `challenges/<nom>/` avec un `Dockerfile` + ton code (voir les challenges existants comme
   modèle : app Flask minimale, flag en variable d'environnement ou fichier).
2. Ajoute le service dans `docker-compose.yml` avec un nouveau port host.
3. Ajoute une entrée dans `setup/challenges.json` (name, category, value, flag, description).
4. Écris le cours correspondant dans `courses/`.
5. `docker compose up -d --build` puis `docker compose run --rm setup` pour réimporter.

## Sécurité — pourquoi c'est sûr de faire ça en local

- Chaque challenge tourne dans son propre conteneur, isolé.
- Le service `ssrf-internal` n'a volontairement **aucun port publié** vers le host : il n'est
  joignable que depuis le réseau docker interne, exactement comme un vrai service d'administration.
- Les vulnérabilités sont concentrées dans du code applicatif jetable (ces petites apps Flask),
  jamais dans CTFd lui-même.
- Ne modifie pas `docker-compose.yml` pour exposer ces services au-delà de `localhost`/ton réseau
  local — ce sont des cibles d'entraînement, pas des applications à durcir pour la prod.
