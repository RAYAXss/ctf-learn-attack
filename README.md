# Polygone — la taverne des assaillants

Plateforme CTF auto-hébergée, basée sur [CTFd](https://ctfd.io/), avec **19 applications
volontairement vulnérables** et un portail d'entraînement ("Polygone") habillé en **taverne
médiévale** (bois, parchemin, cuivre, typographie manuscrite) : cours détaillé par attaque (résumé,
sous-types, schéma de l'attaque, commandes concrètes), soumission de flag avec score et déblocage
d'une section Défense, et un onglet Actus sécu (flux CISA KEV en direct).

Chaque challenge porte un **nom de quête** fantasy suivi du **type d'attaque exact** (ex. *"Le
Portier Soupçonneux — SSRF Liste Noire Contournable"*), et affiche sa **difficulté** (Facile /
Normal / Difficile) — plus un challenge est difficile, plus il rapporte de points.

> ⚠️ **Usage local uniquement.** Toutes les applications de ce dépôt sont **volontairement
> vulnérables**. Ne jamais les exposer sur Internet ni sur un réseau partagé : lance-les
> uniquement sur ta machine, en local, pour t'entraîner.

## Ce que ça contient

19 quêtes, groupées en 3 catégories (comme dans le portail), avec deux variantes **Facile +
Difficile** en plus du poste "Normal" d'origine pour IDOR, XSS, LFI et SSRF.

### 🧪 Injection

| Quête | Attaque | Difficulté | Port | Pts | Cours |
|---|---|---|---|---|---|
| L'Échoppe Bavarde | SQLi — In-Band | Normal | http://localhost:5001 | 100 | `courses/01-sqli.md` |
| Le Forgeron Silencieux | SQLi — Blind Booléenne | Normal | http://localhost:5009 | 150 | `courses/01b-sqli-blind-boolean.md` |
| Le Sablier de l'Alchimiste | SQLi — Blind Temporelle | Normal | http://localhost:5010 | 200 | `courses/01c-sqli-blind-time.md` |
| Le Grimoire Sans Loi | Injection NoSQL | Normal | http://localhost:5011 | 150 | `courses/01d-sqli-nosql-injection.md` |
| Le Page aux Ordres | Injection de Commande | Normal | http://localhost:5003 | 150 | `courses/03-command-injection.md` |
| Le Parchemin Partagé | XSS (stocké, vol de cookie) | Normal | http://localhost:5002 | 150 | `courses/02-xss.md` |
| Le Tableau d'Annonces | XSS Réfléchie | **Facile** | http://localhost:5014 | 75 | `courses/02b-xss-facile.md` |
| Le Conseil Sous Scellés | XSS Stockée + CSP contournable | **Difficile** | http://localhost:5015 | 300 | `courses/02c-xss-difficile.md` |

### 🗝️ Accès & réseau

| Quête | Attaque | Difficulté | Port | Pts | Cours |
|---|---|---|---|---|---|
| La Bibliothèque Interdite | LFI / Path Traversal | Normal | http://localhost:5004 | 100 | `courses/04-lfi-path-traversal.md` |
| Le Scribe Négligent | LFI — chemin absolu | **Facile** | http://localhost:5016 | 75 | `courses/04b-lfi-facile.md` |
| L'Archiviste Méfiant | LFI — filtre contournable | **Difficile** | http://localhost:5017 | 275 | `courses/04c-lfi-difficile.md` |
| Le Héraut Naïf | SSRF — pivot interne | Normal | http://localhost:5005 | 200 | `courses/05-ssrf.md` |
| Le Portier Distrait | SSRF — localhost | **Facile** | http://localhost:5018 | 75 | `courses/05b-ssrf-facile.md` |
| Le Portier Soupçonneux | SSRF — liste noire contournable | **Difficile** | http://localhost:5019 | 300 | `courses/05c-ssrf-difficile.md` |
| Le Coffre du Voisin | IDOR | Normal | http://localhost:5006 | 100 | `courses/06-idor.md` |
| Les Reçus du Marchand | IDOR — sans authentification | **Facile** | http://localhost:5012 | 75 | `courses/06b-idor-facile.md` |
| Le Registre du Chancelier | IDOR — BOLA (UUID + JWT) | **Difficile** | http://localhost:5013 | 250 | `courses/06c-idor-difficile.md` |

### 🛡️ Authentification

| Quête | Attaque | Difficulté | Port | Pts | Cours |
|---|---|---|---|---|---|
| La Porte sans Verrou | Brute force d'auth | Normal | http://localhost:5007 | 100 | `courses/07-auth-bruteforce.md` |
| Le Sceau Falsifiable | Attaques de session/cookie | Normal | http://localhost:5008 | 150 | `courses/08-session-attacks.md` |

Chaque challenge a son propre flag, et un service `setup` crée automatiquement le compte admin CTFd
et importe les 19 challenges (catégorie, description, flag) au premier démarrage. Score total du
portail : **2975 points**.

Plusieurs challenges (LFI, IDOR, brute force, SSRF public) exposent aussi un `robots.txt` réaliste,
et certains cours (brute force, IDOR, LFI) expliquent ce que présagent les codes HTTP 401/403/404/429
rencontrés pendant la reconnaissance.

## Prérequis

- Docker + Docker Compose (v2, commande `docker compose`).
- ~5 Go de RAM disponibles (CTFd + MariaDB + Redis + les 19 challenges + MongoDB pour le
  challenge NoSQL + 2 conteneurs avec navigateur headless pour les bots XSS, soit 30 services
  au total dans `docker-compose.yml`).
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

- **Polygone (portail des postes)** : http://localhost:8080 — la page d'entrée, thème taverne
  médiévale : liste des 19 quêtes groupées par catégorie (🧪 Injection, 🗝️ Accès & réseau,
  🛡️ Authentification), avec leur type d'attaque et leur niveau de difficulté affichés, cours
  complet pour chacune (résumé, sous-types de l'attaque, schéma de séquence, commandes copiables
  en un clic), soumission de flag avec score global et déblocage de la section Défense une fois le
  flag trouvé, lien direct vers le challenge, indicateur d'état en temps réel (poste accessible ou
  non), et un onglet **Actus sécu** (catalogue CISA KEV en direct : vulnérabilités activement
  exploitées dans la nature).
- **CTFd (scoreboard + challenges)** : http://localhost:8000
  - Compte admin créé automatiquement : `admin@ctf.local` / `ChangeMe123!` (change-le après connexion)
  - Crée-toi un compte joueur normal (bouton "Register") pour soumettre les flags et suivre ton score.
- **Les 19 challenges** : voir les tableaux ci-dessus (accès direct, pas besoin d'être connecté à CTFd).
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
docker-compose.yml       # orchestration : portail + CTFd + MariaDB + Redis + 19 challenges + MongoDB + 2 bots XSS + news-api + import auto (30 services)
site/                    # portail "Polygone" (page d'accueil statique, servie par nginx sur :8080), thème taverne médiévale
  index.html
  nginx.conf             # sert site/ et proxifie /api/ vers news-api (même origine, pas de CORS)
  build_data.py          # génère assets/data.json à partir de courses/*.md (résumé/sous-types/défense
                          # séparés, flagHash SHA-256, schéma, catégorie + icône, difficulté) —
                          # à relancer si tu modifies un cours
  assets/                # css, js, polices auto-hébergées (dont Cinzel pour les titres), data.json
courses/                 # 1 cheatsheet Markdown par attaque (résumé, sous-types, commandes, défense)
news-api/                # micro-service Flask : flux CISA KEV normalisé pour l'onglet Actus sécu
challenges/
  sqli/                  # boutique vulnérable à l'injection SQL (in-band)
  sqli-blind-bool/       # configurateur vulnérable au SQLi blind boolean-based
  sqli-blind-time/       # vérificateur de coupon vulnérable au SQLi blind time-based
  sqli-nosql/            # API MongoDB vulnérable à l'injection d'opérateur NoSQL ($ne)
  xss/                   # pastebin (XSS stocké/réfléchi) + bot admin Playwright qui se fait voler un cookie
  xss-easy/              # XSS réfléchie sans aucun filtre
  xss-hard/              # XSS stockée, liste noire de motifs + CSP `unsafe-inline` contournable (autofocus/onfocus)
  cmdi/                  # ping checker vulnérable à l'injection de commande
  lfi/                   # portail de pages vulnérable au path traversal
  lfi-easy/              # `os.path.join` qui ignore son dossier de base sur un chemin absolu
  lfi-hard/              # filtre anti-traversal en une seule passe, contournable par `....//`
  ssrf-public/           # app publique avec un "aperçu de lien" (SSRF)
  ssrf-internal/         # service interne non exposé au host, cible du pivot SSRF
  ssrf-easy/             # aperçu d'URL sans restriction, panneau admin sur 127.0.0.1 dans le même conteneur
  ssrf-hard/             # liste noire d'hôtes réelle, contournable via un alias réseau Docker hérité
  ssrf-hard-internal/    # service interne joignable sous son nom ET sous l'alias `legacy-api-gateway`
  idor/                  # mini réseau social, IDOR sur /api/user/<id>/profile
  idor-easy/             # reçus consultables par id, sans aucune authentification
  idor-hard/             # BOLA : UUID leakés via un annuaire, route GET sans vérification de propriétaire
  bruteforce/            # login sans rate-limit + wordlist.txt fournie
  session/               # cookie de session non signé, modifiable côté client
setup/                   # script qui configure CTFd et importe les 19 challenges via son API
```

## Ajouter un challenge

1. Crée `challenges/<nom>/` avec un `Dockerfile` + ton code (voir les challenges existants comme
   modèle : app Flask minimale, flag en variable d'environnement ou fichier).
2. Ajoute le service dans `docker-compose.yml` avec un nouveau port host.
3. Ajoute une entrée dans `setup/challenges.json` (name, category, value, flag, description).
4. Écris le cours correspondant dans `courses/` : titre, **## Résumé**, **## Sous-types**, puis les
   étapes d'exploitation, et termine par **## Défense** (c'est cette dernière section qui est coupée
   automatiquement et affichée seulement après un flag correct — garde bien ce titre exact).
5. Ajoute le poste dans `site/build_data.py` (liste `POSTES` : id, catégorie, nom d'attaque, `app`
   (le nom de quête fantasy, affiché en grand dans le portail), tagline, port, points, fichier de
   cours, **flag** en clair — utilisé uniquement au build pour calculer son hash SHA-256, jamais
   écrit dans `data.json` —, `difficulty` (`"facile"` / `"normal"` / `"difficile"`, défaut
   `"normal"` si omis) et un **diagram** décrivant le schéma de séquence : `actors` + `steps` de
   type `arrow` ou `note`, voir les postes existants comme modèle). Le nom de quête affiché dans
   `app` doit garder le type d'attaque en suffixe dans le titre de la quête (ex. `"Nom — Type
   d'attaque"`) pour rester cohérent avec le reste du portail et de `setup/challenges.json`.
6. Régénère le portail : `pip install markdown && python3 site/build_data.py`.
7. `docker compose up -d --build` puis `docker compose run --rm setup` pour réimporter CTFd.

## Sécurité — pourquoi c'est sûr de faire ça en local

- Chaque challenge tourne dans son propre conteneur, isolé.
- Les services `ssrf-internal` et `ssrf-hard-internal` n'ont volontairement **aucun port publié**
  vers le host : ils ne sont joignables que depuis le réseau docker interne, exactement comme un
  vrai service d'administration. `ssrf-hard-internal` répond en plus sous un second nom DNS
  (`legacy-api-gateway`, via `networks.default.aliases` dans `docker-compose.yml`) pour simuler un
  alias réseau hérité qu'une liste noire de noms d'hôte oublie de couvrir.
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
