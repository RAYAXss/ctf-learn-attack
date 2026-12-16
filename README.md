# CHRONOS

CHRONOS est une plateforme de CTF (*Capture The Flag*) d'entraînement, auto-hébergée et
100% locale, habillée en voyage à travers Elyndor, un royaume fantastique fracturé observé
par le Titan Chronos — elfes, nains, trolls, orcs, humains, sorciers et un Dragon s'y
partagent des terres rongées par des sceaux de magie brisée. Chaque quête cache un sceau
(une vulnérabilité réelle) ; le briser révèle un flag, et le grimoire du royaume — l'onglet
**Explication** — ne s'ouvre, lui, qu'**après** la victoire : faille, exploitation pas à
pas, et correction.

Basé sur [CTFd](https://ctfd.io/) (le moteur de plateforme, scoreboard, comptes, indices),
sur un intranet Flask volontairement vulnérable (**la lisière d'Elyndor**, 10 quêtes), et sur **21
quêtes portées** du dépôt privé `ctf-learn-attack` (alias « Polygone ») — sa boutique
vulnérable, ses injections SQL aveugles, ses SSRF, ses IDOR, son brute force, son
attaque de session, et deux oracles cryptographiques (hash tronqué, extension de longueur),
chacune avec son cours complet et sa correction. Voir [PORTAGE.md](PORTAGE.md) pour le détail
de ce qui a été adapté et pourquoi. Pas de Docker requis : tout tourne en Python pur, dans un
unique `venv` (CTFd + 28 petits serveurs Flask).

## Démarrer

**Première fois** (installe CTFd, crée le `venv`, initialise la base) :

Double-cliquer sur `setup.bat`. Nécessite [Git](https://git-scm.com/) et
[Python 3.10+](https://www.python.org/) installés et dans le `PATH`. Ça télécharge CTFd
3.8.9 et installe ses dépendances : compte quelques minutes la première fois.

**Ensuite, à chaque lancement** :

Double-cliquer sur `start.bat`. Une seule fenêtre démarre les deux serveurs et ouvre le
navigateur (journal CTFd : `ctfd.log`) :

| Service | URL |
|---|---|
| CHRONOS (CTFd, scoreboard, comptes) | http://127.0.0.1:8000 |
| La lisière d'Elyndor (cibles Web/Fichiers) | http://127.0.0.1:5000 |
| 19 quêtes du Grimoire de Polygone | http://127.0.0.1:5001 à 5019 (voir le tableau plus bas, ou l'énoncé de chaque quête dans CTFd) |
| 2 oracles du Grimoire des Chiffres | http://127.0.0.1:5020 (hash tronqué), 5021 (extension de longueur) |
| 3 quêtes PHP « Scribes de Verre » | http://127.0.0.1:5022 (eval), 5023 (upload), 5024 (upload filtré) |

28 process Python tournent en tout (CTFd + la lisière d'Elyndor + 19 quêtes + 2 oracles crypto + 3 quêtes PHP + 2 services
internes SSRF) : la première fenêtre peut prendre quelques secondes à tout démarrer.

**Aucune connexion n'est demandée.** Le plugin `chronos_autologin` (voir
`plugins/chronos_autologin/`) connecte automatiquement tout visiteur sur un
compte partagé `joueur` dès qu'il ouvre http://127.0.0.1:8000 : pas d'écran de
login, pas d'inscription, la progression est juste commune à qui que ce soit
utilisant cette instance locale — cohérent avec l'esprit « outil d'entraînement
pour apprendre », pas un CTF multi-joueurs à cloisonner. Les liens Login/Register
et les onglets de compte (Profil, Scoreboard, Notifications...) sont masqués du
menu pour cette raison ; leurs routes restent joignables si besoin.

Pour administrer la plateforme (gérer les quêtes, voir tous les comptes...),
aller directement sur http://127.0.0.1:8000/login et se connecter avec :

| Rôle | Identifiant | Mot de passe |
|---|---|---|
| Admin | `admin` | `Admin123!` |

Pour arrêter : `Ctrl+C` dans la fenêtre, ou la fermer.

## Les trois règles d'Elyndor

1. **Format du flag.** Chaque flag a la forme `flag{quelque_chose}`. **Seule la partie
   entre les accolades compte** : tu peux soumettre `flag{quelque_chose}` ou juste
   `quelque_chose`, les deux sont acceptés par CTFd (deux écritures de flag enregistrées
   pour chaque quête).
2. **Les indices sont des potions, pas de l'eau.** Débloquer un indice (bouton **Potion
   d'indice**) **coûte des points**, déduits immédiatement de ton score. La toute première
   quête (« Le Premier Pas », catégorie 0, gratuite) donne 20 points de mana de départ —
   sans ça, un compte à 0 point ne pourrait s'offrir aucun indice ailleurs (CTFd refuse un
   déverrouillage si le score est insuffisant). Solutionne-la en premier.
3. **Le grimoire s'ouvre après la victoire.** L'onglet **Explication** (la `Solution` CTFd)
   d'une quête reste verrouillé tant que tu n'as pas soumis le bon flag — rien n'est
   spoilé avant.

**Les Cours.** La théorie de chaque catégorie (lien **Les Cours** dans la barre de navigation
CTFd, ou directement `http://127.0.0.1:8000/cours`) vit dans des sous-onglets dédiés, en dehors
des énoncés de quête (qui restent concrets : cible, données propres à l'instance). Chaque
sous-onglet propose une vue d'ensemble détaillée (définition, sous-types, impact réel) toujours
visible, puis une section **Méthodologie d'attaque** floutée et cadenassée tant que tu n'as pas
résolu toutes les quêtes de la catégorie — la correction détaillée de chaque quête, elle, reste
dans son propre onglet Explication après résolution. 

**L'accueil** montre en un coup d'œil quoi faire : le cadran de Chronos (les 8 royaumes
posés comme les heures d'une horloge, l'aiguille pointe le prochain à attaquer), un bouton
**Commencer** / **Continuer** qui ouvre directement la prochaine quête non résolue, ta
progression, les 3 gestes du jeu et le parcours royaume par royaume avec la faille réelle de
chacun. Les trois règles restent accessibles via **Règles** dans le menu.

**Le thème** vit dans le plugin `plugins/chronos_theme/` (CSS, JS, polices auto-hébergées) :
`seed_ctfd.py` se contente de pointer la config CTFd `theme_header` vers ces fichiers. Après
une modification du thème : `ctfd\.venv\Scripts\python seed_ctfd.py --style` (ne touche pas
à la progression), puis relancer `start.bat`.

## Les quêtes

### 0 — Le Sanctuaire de Chronos (Bienvenue)
Tutoriel offert : explique les trois règles ci-dessus et donne le mana de départ.

### 1 à 5 — La Lisière d'Elyndor (Web / Fichiers)
Chaque quête cible une page réelle de l'intranet vulnérable (`http://127.0.0.1:5000`). Le
flag s'affiche en clair, **sauf pour les 3 quêtes de reconnaissance les plus faciles**
(catégorie 1 — Forêt des Elfes) où il reste encodé en **Base64** : juste assez pour apprendre
à le reconnaître et le décoder (CyberChef, `base64 -d`, `atob()` dans la console du
navigateur) une fois, sans en faire une étape répétée à chaque quête.

| # | Quête | Catégorie | Faille | Points | Indice |
|---|---|---|---|---|---|
| 1 | Le Message de l'Éclaireuse Elfe | 1 — Forêt des Elfes | Commentaire HTML | 50 | 10 |
| 2 | La Carte du Garde-Forêt | 1 — Forêt des Elfes | `robots.txt` | 50 | 10 |
| 3 | Le Murmure des Feuilles | 1 — Forêt des Elfes | En-tête HTTP | 50 | 10 |
| 4 | Le Forgeron Naïf | 2 — Forges Naines | Vérification côté client | 100 | 20 |
| 5 | L'Apprenti Devenu Maître-Forgeron | 2 — Forges Naines | Cookie modifiable | 100 | 20 |
| 6 | Le Registre du Voyageur Voisin | 3 — Ponts du Troll | IDOR | 100 | 20 |
| 7 | Le Portail du Camp Orc | 4 — Camp des Orcs | Injection SQL | 150 | 30 |
| 8 | Le Miroir Enchanté | 4 — Camp des Orcs | XSS réfléchie | 150 | 30 |
| 9 | Les Archives Interdites | 5 — Archive des Humains | Path traversal | 150 | 30 |
| 10 | Le Cri de Guerre Orc | 4 — Camp des Orcs | Injection de commande (simulée) | 200 | 40 |

### 6 — Le Trésor du Dragon (Cryptographie)
La plupart se jouent entièrement hors ligne : pas de serveur à attaquer, juste un chiffre à
casser (chaque quête indique l'outil le plus adapté). Deux d'entre elles (hash tronqué,
extension de longueur) ont, elles, un petit serveur-oracle dédié — impossible de les vérifier
sans interaction, voir [PORTAGE.md](PORTAGE.md).

| Quête | Attaque | Points | Indice | Outil / méthode |
|---|---|---|---|---|
| Le Sceau du Coffre | Base64 (encodage, pas un chiffrement) | 50 | 10 | [CyberChef](https://gchq.github.io/CyberChef/) |
| Le Message du Héraut Imprudent | César (ROT-N) | 75 | 15 | [dCode — César](https://www.dcode.fr/chiffre-cesar) |
| Le Registre du Gardien du Trésor | MD5 non salé (dictionnaire) | 100 | 20 | [CrackStation](https://crackstation.net/) |
| Le Sceau Tronqué | Hash SHA-256 tronqué (16 bits) | 100 | 20 | script local (port 5020) |
| Le Carnet du Marchand | Vigenère (clé répétée) | 150 | 30 | [dCode — Vigenère](https://www.dcode.fr/chiffre-vigenere) |
| Le Parchemin Allongé | Extension de longueur (SHA-256 sans HMAC) | 150 | 30 | `hlextend` / script local (port 5021) |
| La Racine Cubique Interdite | RSA petit exposant (e=3), sans padding | 250 | 50 | script Python (racine cubique entière) |
| Les Modules Jumeaux | RSA module commun (facteur premier partagé, GCD) | 250 | 50 | script Python (`math.gcd`) |
| La Clé Jumelle | XOR à clé répétée, encodages empilés | 200 | 40 | [CyberChef](https://gchq.github.io/CyberChef/) (XOR Brute Force) |
| Le Sceau du Dragon Naïf | RSA à petit module (factorisable) | 300 | 60 | [FactorDB](https://factordb.com/) |

### 2, 3, 4, 5, 7 — Grimoire de Polygone (19 quêtes portées)

Portées du dépôt `ctf-learn-attack`, avec leur cours complet (résumé, sous-types, technique,
commandes) visible **dans l'énoncé** avant résolution, et leur correction courte dans
l'onglet Explication une fois le flag trouvé. Voir [PORTAGE.md](PORTAGE.md) pour le détail
des adaptations (pas de Docker, pas de vrai bot navigateur, etc.) — la leçon de sécurité de
chaque quête, elle, n'a pas changé.

| Quête | Faille | Difficulté | Points | Port |
|---|---|---|---|---|
| Le Marché Orc Bavard | Injection SQL (in-band) | Normal | 100 | 5001 |
| Le Trophée Partagé | XSS stockée + bot admin | Normal | 150 | 5002 |
| Le Coursier aux Ordres | Injection de commande (simulée) | Normal | 150 | 5003 |
| La Bibliothèque Interdite | LFI / Path traversal | Normal | 100 | 5004 |
| Le Familier Naïf | SSRF (pivot réseau interne) | Normal | 200 | 5005 |
| Le Péage Mal Gardé | IDOR | Normal | 100 | 5006 |
| La Porte sans Verrou | Brute force d'authentification | Normal | 100 | 5007 |
| Le Sceau Falsifiable | Attaque de session (cookie non signé) | Normal | 150 | 5008 |
| Le Chaman Silencieux | SQLi blind booléenne | Normal | 150 | 5009 |
| Le Sablier du Chaman | SQLi blind temporelle | Normal | 200 | 5010 |
| Le Rituel Sans Loi | Injection NoSQL | Normal | 150 | 5011 |
| Les Jetons de Passage | IDOR (facile) | Facile | 75 | 5012 |
| Le Registre du Péager | IDOR (difficile, UUID + JWT) | Difficile | 250 | 5013 |
| Le Totem d'Annonces | XSS réfléchie (facile) | Facile | 75 | 5014 |
| Le Conseil de Guerre Scellé | XSS stockée + CSP (difficile) | Difficile | 300 | 5015 |
| Le Scribe Négligent | LFI (facile) | Facile | 75 | 5016 |
| L'Archiviste Méfiant | LFI filtre contournable (difficile) | Difficile | 275 | 5017 |
| L'Apprenti Sorcier Distrait | SSRF (facile, panneau local) | Facile | 75 | 5018 |
| Le Sorcier Soupçonneux | SSRF liste noire contournable (difficile) | Difficile | 300 | 5019 |

### 4, 5 — Scribes de Verre (3 quêtes PHP, simulé)

Injection de code et exécution de code via upload, sur des cibles **PHP simulées** (aucun
interpréteur PHP, aucun `subprocess`, aucun `eval`/`exec` Python sur l'entrée — même principe
« simulé » que les quêtes d'injection de commande ; voir `common_quests.py`).

| Quête | Faille | Difficulté | Points | Port |
|---|---|---|---|---|
| Le Parchemin Exécutable | Injection de code PHP (`eval`) | Normal | 175 | 5022 |
| Le Grimoire Téléversé | Upload de webshell PHP | Facile | 150 | 5023 |
| Le Sceau du Scribe | Upload filtré (balise PHP héritée `<script language="php">`) | Difficile | 300 | 5024 |

### Chantier en cours — Le Bastion Binaire (bientôt)

Un royaume **en construction**, affiché sur l'accueil et la page des défis mais **pas encore
jouable** (il ne compte pas dans le score) : vulnérabilités applicatives hors-navigateur où l'on
**télécharge un fichier** à analyser soi-même — rétro-ingénierie, dépassement de tampon (*buffer
overflow*), analyse de format de fichier, débogage/patching de binaire.

Score total d'Elyndor : **6 345 points**, 43 quêtes.

> **Ordre d'affichage des catégories.** CTFd trie le tableau des challenges par valeur en
> points croissante (comportement natif, pas une bizarrerie CHRONOS) — les catégories
> n'apparaissent donc pas forcément dans l'ordre 0, I, II... mais chaque quête reste bien
> rangée sous l'intitulé de sa propre catégorie.

## Fichiers

- `challenges_data.py` : **source unique** de toutes les quêtes (énoncés/cours, flags,
  indices, corrections, textes chiffrés de la Cryptographie). Modifier un flag ici le
  change partout — ne jamais le dupliquer ailleurs.
- `vulnapp/app.py` : intranet VulnCorp (Flask), cible des 10 quêtes Web/Fichiers du
  prototype initial (Base64 par-dessus chaque flag).
- `quests/` : les 21 quêtes à serveur dédié (19 du Grimoire de Polygone + 2 oracles crypto
  `hash_trunc.py`/`hash_ext.py`), un fichier par quête (`quests/sqli.py`, `quests/ssrf_easy.py`,
  ...), chacune son propre serveur Flask sur son propre port. `quests/bruteforce/wordlist.txt` :
  la liste de mots de passe fournie à la quête brute force.
- `scripts/verify_crypto.py` : revérifie offline que chaque chiffré/encodage du Grimoire des
  Chiffres déchiffre bien vers le flag attendu (et que les deux oracles crypto sont cohérents) —
  à lancer après toute modification de `CRYPTO` dans `challenges_data.py`.
- `common_quests.py` : aides partagées par les quêtes SSRF (en-tête secret, résolution
  d'alias) et par la quête NoSQL (émulation d'opérateurs Mongo). Voir
  [PORTAGE.md](PORTAGE.md).
- `seed_ctfd.py` : (ré)initialise CTFd à partir de `challenges_data.py` — comptes, quêtes,
  thème, page d'accueil. `seed_ctfd.py --style` ne touche qu'au thème et à la page
  d'accueil, sans effacer la progression déjà enregistrée.
- `test_e2e.py` : test complet — exploite les 10 failles Web, les 19 quêtes portées
  (injection SQL aveugle incluse, via oracle booléen/temporel) et les 2 oracles crypto (collision
  de hash tronqué, forgerie par extension de longueur, en pur Python), résout le tutoriel, boit
  une potion d'indice sur chaque quête (vérifie la perte de points), résout les 43 quêtes
  avec le bon format de flag, vérifie l'apparition de l'explication seulement après
  résolution, puis supprime son compte de test.
- `setup.bat` : installation complète (clone CTFd, crée le `venv`, installe les
  dépendances, seed). À lancer une seule fois.
- `start.bat` / `run.py` : lance les 25 services dans une fenêtre.
- `PORTAGE.md` : détail des adaptations nécessaires pour faire tourner les quêtes du
  Grimoire de Polygone sans Docker (bac à sable mémoire pour les LFI, shell simulé,
  en-tête secret pour les SSRF, Mongo émulé, bot XSS simulé).
- `ctfd/` : CTFd 3.8.9 et son environnement Python (`ctfd/.venv`) — **non versionné**
  (voir `.gitignore`), recréé par `setup.bat`.

## Modifier une quête / remettre à zéro

1. Fermer la fenêtre de CHRONOS.
2. Modifier `challenges_data.py`.
3. `ctfd\.venv\Scripts\python seed_ctfd.py` — **efface toute la progression et les
   comptes** puis recrée tout. Pour ne changer que le thème/la page d'accueil sans rien
   effacer : `seed_ctfd.py --style`.
4. Relancer `start.bat`.

Vérifier que tout fonctionne (serveurs démarrés) :
`ctfd\.venv\Scripts\python test_e2e.py`

## Ajouter une quête

- **Web/Fichiers du prototype initial** (cible l'intranet VulnCorp) : ajouter une route
  dans `vulnapp/app.py` qui affiche `flag_box("ma_cle")` (encode automatiquement en
  Base64), ajouter le secret dans `FLAGS` et l'entrée complète dans `WEB_CHALLENGES`
  (`challenges_data.py`).
- **Cryptographie, cas purement calculable** (hors ligne) : ajouter le secret dans `FLAGS`,
  calculer le texte chiffré/encodé correspondant (voir le style de `CRYPTO` dans
  `challenges_data.py` — `scripts/verify_crypto.py` sert à revérifier ce calcul), ajouter
  l'entrée dans `CRYPTO_CHALLENGES` avec un outil adapté au chiffre.
- **Cryptographie, cas nécessitant une vérification côté serveur** (ex. une collision de hash
  tronqué, une forgerie de MAC) : aucun calcul ne prouve seul la réussite, il faut un petit
  oracle Flask — suivre le modèle `quests/hash_trunc.py` / `quests/hash_ext.py` : `GET /` publie
  les données de l'énigme, `POST /verify` valide la réponse et renvoie le flag. Même ajout dans
  `run.py` (`QUEST_APPS`) et `WEB2_CHALLENGES` (avec `base_url`) qu'une quête portée.
- **Quête portée du Grimoire de Polygone** : créer `quests/ma_quete.py` (nouveau port,
  libre dans la liste `QUEST_APPS` de `run.py`), ajouter le secret dans `FLAGS` et
  l'entrée complète (avec `"base_url"`) dans `WEB2_CHALLENGES` (`challenges_data.py`) —
  description = cours complet visible avant résolution, `defense` = correction courte
  visible après.
- Dans tous les cas : relancer `seed_ctfd.py` (efface la progression) pour que la
  nouvelle quête apparaisse, et ajouter son exploit dans `test_e2e.py`.

## Sécurité

- L'intranet VulnCorp, les 19 quêtes portées et les 2 oracles crypto sont **volontairement
  vulnérables**. Tout écoute uniquement sur `127.0.0.1` : ne jamais rendre ces ports
  accessibles depuis le réseau. Garde-fous : la traversée de répertoires (intranet et LFI
  portées) reste dans un bac à sable (dossier dédié ou système de fichiers simulé en mémoire
  — voir [PORTAGE.md](PORTAGE.md)), l'injection de commande est toujours simulée (aucune
  commande réelle exécutée, jamais), l'injection SQL vise des bases SQLite jetables en mémoire.
- Les services "internes" visés par les quêtes SSRF refusent toute requête qui n'a pas été
  pivotée par le service public vulnérable (en-tête secret ajouté automatiquement par
  celui-ci) — voir [PORTAGE.md](PORTAGE.md) pour le détail de cette adaptation.
- La limite anti-bruteforce par défaut de CTFd (10 soumissions ratées/minute, tous
  challenges confondus) a été relevée à 40 dans `seed_ctfd.py` : CHRONOS est un outil
  d'entraînement solo, pas une compétition en ligne, et un joueur qui teste plusieurs
  charges XSS/SQLi d'affilée (43 quêtes à résoudre) ne devrait pas se faire bloquer pour ça.
- CTFd lui-même n'est jamais modifié : toute la surface volontairement vulnérable est
  concentrée dans `vulnapp/` et `quests/`, du code jetable et isolé.

## Pourquoi pas de Docker

Cette machine n'a pas Docker installé, et l'objectif n°1 était « un site qui se lance en
local facile à prendre en main ». CHRONOS tourne donc entièrement en Python pur (CTFd +
28 petits serveurs Flask), dans un seul `venv`, sans conteneurs — zéro friction
d'installation au-delà de Python et Git. Voir [PORTAGE.md](PORTAGE.md) pour le détail des
adaptations que ce choix a demandées sur les quêtes portées du Grimoire de Polygone.

## Fonctionnalités du portail Polygone non reprises

Le dépôt d'origine inclut aussi un portail web dédié (thème taverne médiévale — l'inspiration
directe du thème CHRONOS), un onglet **Actus sécu** (flux CISA KEV en direct) et un
**indicateur d'état en temps réel** par poste. CHRONOS réutilise CTFd comme portail plutôt
que ce site statique séparé ; ces deux fonctionnalités spécifiques au portail n'ont donc pas
d'équivalent ici (détail dans [PORTAGE.md](PORTAGE.md)).

## Pistes pour la suite (non implémenté ici)

- **Variantes Facile/Difficile** pour les quêtes du prototype initial (recon, authentification
  côté client) qui n'en ont pas encore, à l'image de celles déjà portées du Grimoire de Polygone.
- **Onglet Actus sécu** (flux CISA KEV) et **indicateur d'état par poste**, repris du portail
  Polygone d'origine (voir PORTAGE.md).
- **Favicon et icône d'Elyndor** personnalisés (actuellement l'icône par défaut de CTFd).
- **Plugin de hint "à crédit"** si on veut un jour permettre un score négatif plutôt que de
  compter sur la quête tutoriel pour amorcer le mana (CTFd refuse par défaut un
  déverrouillage d'indice si le score est insuffisant — voir `CTFd/api/v1/unlocks.py`).
