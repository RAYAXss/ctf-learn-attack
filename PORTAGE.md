# Portage du Grimoire de Polygone (ctf-learn-attack) vers CHRONOS

CHRONOS reprend 21 quêtes du dépôt privé `ctf-learn-attack` (alias interne
« Polygone ») — ses catégories (Injection, Accès & réseau devenu SSRF +
Contrôle d'accès, Authentification), 5 de ses 9 quêtes de cryptographie, ses
noms de quête, ses cours complets et leur correction (Défense). Cette page
documente ce qui a changé pour que tout tourne **sans Docker**, en Python
pur, sur une seule machine — et pourquoi.

## Pourquoi pas Docker

Cette plateforme vise « un site qui se lance en local facile à prendre en
main ». La machine de développement n'a pas Docker installé, et CHRONOS a
délibérément gardé cette contrainte : zéro conteneur, zéro docker-compose,
juste des process Python (CTFd + environ 23 petits serveurs Flask) lancés
par `run.py`. Première conséquence directe : **toutes les isolations réseau
du dépôt d'origine (conteneurs séparés, réseau docker interne, noms DNS
internes) n'existent plus** — chaque adaptation ci-dessous existe pour
compenser précisément cette perte, sans jamais changer la leçon de sécurité
enseignée.

## Adaptations par famille de quête

### Injection de commande (`p_cmdi`)
Le dépôt d'origine exécute un vrai `ping` via `subprocess` + `shell=True`
dans un conteneur jetable. **Exécuter une vraie commande shell directement
sur la machine de l'utilisateur serait dangereux** (c'est littéralement de
l'exécution de code arbitraire sur son vrai PC). `quests/cmdi.py` reprend
donc le shell **simulé** déjà utilisé par la quête intranet "L'Écho de la
Commande" (`vulnapp/app.py`) : aucune commande n'est réellement exécutée,
mais le comportement observable (séparateurs `;`/`&&`/`||`, `cat /flag.txt`)
reste fidèle à un vrai shell Linux.

### LFI / Path Traversal (`p_lfi`, `p_lfi_easy`, `p_lfi_hard`)
Les trois bugs portés sont de pures manipulations de chemin (`os.path.join`,
`../`, un filtre par `replace()` en une passe) — aucun n'a besoin d'un vrai
disque pour être démontré fidèlement. `quests/lfi*.py` utilisent donc un
petit système de fichiers **simulé en mémoire** (un dict Python), pour
pouvoir lancer ces postes nativement sans jamais risquer de lire un vrai
fichier de la machine qui héberge CHRONOS. La résolution de chemin
(`os.path.join`, `os.path.normpath`) est le VRAI appel Python — le bug
démontré est donc authentique, seule l'ouverture finale du "fichier" change.

### SSRF (`p_ssrf`, `p_ssrf_easy`, `p_ssrf_hard` + leurs cibles internes)
C'est l'adaptation la plus profonde. Sans Docker, « le `127.0.0.1` du
serveur » et « le `127.0.0.1` du joueur » sont **littéralement la même
adresse** : la prémisse « le joueur ne peut pas atteindre ce service
directement, seul le serveur vulnérable le peut » n'est plus vraie par
défaut. `common_quests.py` restaure cette frontière de deux façons :

1. **En-tête secret.** Chaque service "interne" (`ssrf_internal.py`,
   `ssrf_hard_internal.py`, le panneau admin de `ssrf_easy.py`) refuse toute
   requête qui ne porte pas un en-tête précis. Seule la fonction
   `fetch_ssrf()` (utilisée par les apps SSRF vulnérables) l'ajoute
   automatiquement — le joueur n'a jamais besoin de le connaître, exactement
   comme il n'aurait jamais eu besoin de connaître une règle de pare-feu
   Docker. Une requête directe sur le port interne est donc bien refusée ;
   seul le pivot via la quête fonctionne.
2. **Résolution de noms.** Les noms DNS internes du dépôt d'origine
   (`ssrf-internal`, `ssrf-hard-internal`, l'alias `legacy-api-gateway`)
   n'existent plus réellement : `SSRF_HOST_MAP` les réécrit vers un port
   local précis. La leçon (un alias réseau non couvert par une liste noire)
   reste intacte.
3. **Port du panneau "local".** La quête "Le Portier Distrait" utilisait le
   port 5001 pour son panneau admin colocalisé — déjà pris ici par la quête
   SQLi "L'Échoppe Bavarde". Il tourne donc sur le port 5091 à la place
   (seul le numéro change, pas la leçon).

**Limite assumée :** rien n'empêche *techniquement* un joueur curieux de
requêter `127.0.0.1:5101` (le service "interne" du SSRF normal) directement
avec `curl`, en dehors de l'en-tête secret qu'il ne connaît pas — mais le
service le refuserait (403) puisqu'il n'a pas l'en-tête. En déploiement réel,
une vraie segmentation réseau (ou un conteneur Docker) rendrait cet accès
impossible à la racine, pas juste refusé poliment.

### Injection NoSQL (`p_sqli_nosql`)
Pas de MongoDB installé. `common_quests.mongo_like_find_one` émule les
opérateurs documentés dans le cours (`$ne`, `$gt`, `$exists`, `$regex`) sur
une petite collection Python en mémoire — la faille démontrée (confusion
entre une valeur et un opérateur de requête) est identique à celle d'un vrai
MongoDB mal validé.

### SQLi blind booléenne / temporelle (`p_sqli_bb`, `p_sqli_bt`)
Portées telles quelles (SQLite + fonction `SLEEP()` enregistrée à la main,
exactement comme dans le dépôt d'origine) : aucune adaptation nécessaire,
ce sont déjà de simples process SQLite locaux.

### XSS stockée + bot admin (`p_xss`, `p_xss_hard`)
Le dépôt d'origine fait visiter les pastes/pétitions signalés par un vrai
bot Playwright (navigateur headless, service séparé). Sans Docker, pas de
Playwright installé. `quests/xss.py` et `quests/xss_hard.py` simulent
directement ce que ce bot ferait : au moment du signalement
(`/report`/`/submit`), le serveur vérifie si le contenu stocké contiendrait
un vecteur JS qui s'exécuterait dans un vrai navigateur (balise `<script>`
ou gestionnaire `on*=` hors liste noire + `autofocus` pour la variante
difficile), et si oui, simule lui-même l'exfiltration du cookie admin vers
`/collect`. Le flux observable par le joueur (créer, signaler, consulter
`/leaks`) est identique à celui du dépôt d'origine.

### IDOR, brute force, session (`p_idor*`, `p_bruteforce`, `p_session`)
Portées sans adaptation : ce sont déjà de simples apps Flask en mémoire,
sans dépendance à Docker. `p_idor_hard` utilise PyJWT (ajouté à
`req-win.txt`), comme le dépôt d'origine.

## Les Cours : sous-onglets, contenu exhaustif, méthodologie cadenassée

Trois évolutions de la page "Les Cours" après son premier jet :

- **Numéros arabes, pas romains** : les 8 catégories CTFd (`challenges_data.py`) et toutes les
  références croisées (`section N` dans les énoncés) sont passées de I–VII à 1–7, partout
  (quêtes, `Les Cours`, README). Les intitulés d'onglet de la page Les Cours, eux, perdent en
  plus l'allusion fantastique (`COURSES[i]["title"]` = "1 — Repérage", pas "1 — La Forêt des
  Elfes (Repérage)") ; la catégorie CTFd complète, elle, garde son nom de royaume. Les deux
  chaînes sont découplées dans `COURSES` : `category` (clé de regroupement, doit matcher EXACTEMENT
  la catégorie CTFd) et `title` (titre d'onglet affiché).
- **Sous-onglets + contenu bien plus détaillé** : chaque catégorie a son propre panneau
  (boutons `.course-tab-btn`, JS vanille, pas de dépendance CTFd), avec une vue d'ensemble
  nettement étoffée (sous-types additionnels même quand aucune quête ne les couvre — ex. BFLA,
  SSTI/LDAP/XXE, padding oracle, SSRF aveugle/métadonnées cloud — pour que le cours reste une
  référence complète, pas un résumé des seules quêtes présentes).
- **Méthodologie d'attaque cadenassée** : chaque panneau a un bloc `.course-gated` (flou CSS +
  cadenas dessiné, pas un emoji) contenant les étapes d'attaque concrètes. Un script en fin de
  page appelle `/api/v1/users/me/solves` (l'endpoint "mes résolutions" de l'API CTFd) et retire
  le verrou seulement si TOUTES les quêtes de `data-quests` (liste JSON des noms de quête de
  cette catégorie) apparaissent dans les solves du joueur connecté. Un visiteur anonyme ou qui
  n'a rien résolu reste verrouillé par défaut (l'appel API échoue ou renvoie une liste vide).
  Vérifié de bout en bout avec un compte jetable : résoudre les 3 quêtes de la catégorie 1 (voir
  `scripts/` — pas de script permanent ajouté, test ad-hoc) débloque bien son panneau, pas celui
  d'une autre catégorie. Comme le contenu est généré en HTML brut (onglets, cadenas) plutôt
  qu'en markdown pur, `seed_ctfd.py` embarque un petit convertisseur maison
  (`_course_md_to_html`) pour le gras/italique/code/listes — un bloc HTML brut n'étant pas
  réinterprété comme markdown par le moteur de CTFd.

## Page d'accueil CTFd simplifiée

L'ancienne page d'accueil (hero + 3 cartes de règles + grille des 8 catégories) est devenue
volontairement minimale : titre, un paragraphe, deux boutons (**Les Défis**, **Les Cours**), et
un bouton **Règles** fixé en haut à droite qui ouvre une modale (CSS/JS maison, pas de
dépendance Bootstrap JS) reprenant les trois règles du jeu. La grille des catégories a été
retirée (ce rôle est repris par la page Les Cours) ; le bandeau ("kicker") au-dessus du titre a
aussi été retiré — un repère visuel qui n'ajoutait pas d'information propre.

## Page "Les Cours" : la théorie quitte les énoncés de quête

Chaque énoncé de quête embarquait sa propre théorie générale (paragraphes "Résumé"/
"Sous-types"), répétée presque à l'identique entre quêtes d'une même famille (les 4 quêtes
SQLi expliquaient chacune l'injection SQL en général, par exemple). Cette théorie vit
maintenant une seule fois, par catégorie, sur une page CTFd dédiée ("Les Cours", route
`/cours`) : créée via `Pages(route="cours", ...)` dans `seed_ctfd.py` — toute route autre que
`index` apparaît automatiquement dans la barre de navigation CTFd (voir
`CTFd/utils/config/pages.py:get_pages()`). Les énoncés de quête ne gardent que ce qui est
concret à CETTE instance (cible, identifiants, données chiffrées, méthode d'outil) ; un
renvoi court (`*(Théorie ... : voir la page Les Cours, section N.)*`) remplace le paragraphe
déplacé. La correction détaillée de chaque quête reste exactement où elle était : dans son
onglet Explication, débloqué après résolution.

Dans le même geste, le degré de "fantaisie" dans les énoncés a été réduit : plusieurs mots
techniques (formulaire, moteur de recherche, aperçu de lien, outil d'administration réseau,
mini réseau social) avaient été remplacés par une métaphore fantastique qui masquait le
contexte réel de la vulnérabilité (ex. "miroir de divination" au lieu de "moteur de
recherche" — perdant l'indice qu'il s'agit d'un champ de recherche avec un paramètre de
requête). Le nom des quêtes et des catégories reste fantastique ; le corps technique des
énoncés, lui, nomme les choses par leur nom réel, avec juste une touche de décor.

## Format du flag : `flag{...}` remplace `CHRONOS{...}`

Le flag s'écrit maintenant `flag{...}` (convention CTF la plus courante), plus `CHRONOS{...}`.
Changement d'une seule constante (`FLAG_WRAP` dans `challenges_data.py`), mais qui imposait de
recalculer les chiffrés qui embarquent le texte complet du flag comme clair : César, Vigenère,
XOR empilé, RSA racine cubique, RSA module commun (5 quêtes — revérifiées par
`scripts/verify_crypto.py`). Les autres (`cr_rsa` factorisable, `cr_hash`, les deux oracles)
n'embarquent qu'un nombre ou un mot nu, pas l'enveloppe : inchangés. Piège réel rencontré en
ajustant `vulnapp/app.py` : le nouveau motif `flag\{...\}` cherché par `test_e2e.py` collisionnait
avec la classe CSS `.flag{...}` du thème (même texte littéral) — renommée `.flagbox`.

## Base64 réservé aux 3 quêtes de reconnaissance les plus faciles

Les 10 quêtes de la lisière d'Elyndor affichaient TOUTES leur flag en Base64. Désormais seules
`source`, `robots` et `headers` (catégorie I, les plus faciles) le gardent — assez pour apprendre
à le reconnaître et le décoder une fois ; les 7 autres (`jslogin`, `cookie`, `idor`, `sqli`,
`xss`, `traversal`, `cmdi`) affichent le flag en clair, pour que la difficulté reste dans
l'exploitation et non dans un décodage répété à chaque quête. `vulnapp/app.py` centralise ce
choix dans `B64_KEYS` et `reveal(key)`.

## Reskin fantastique : Elyndor remplace la taverne

Le thème initial (taverne intemporelle) a été remplacé par un cadre de haute fantaisie :
Elyndor, un royaume fracturé entre sept peuples, chacun associé à une catégorie de quêtes
selon un mapping pensé pour que la métaphore serve la leçon de sécurité, pas l'inverse :

| Catégorie | Peuple / lieu | Pourquoi ce choix |
|---|---|---|
| I — Repérage | Forêt des Elfes | Sens aiguisés, sentiers cachés : la reconnaissance. |
| II — Authentification | Forges Naines | Portes, verrous, sceaux-runes : l'authentification. |
| III — Contrôle d'accès | Ponts du Troll | Un péager censé vérifier chaque voyageur, et qui ne le fait pas : l'IDOR. |
| IV — Injection | Camp des Orcs | Force brute, rituels chaotiques : l'injection. |
| V — Fichiers | Archive des Humains | Bibliothèques, archives interdites : le LFI. |
| VI — Cryptographie | Trésor du Dragon | Énigmes, runes, trésors à déchiffrer : la cryptographie. |
| VII — SSRF | Voies du Sorcier | Un familier qui va chercher ce qu'on lui demande, sans vérifier qui demande : le SSRF. |

Seuls les **noms** (titres de quête, catégories, texte de mise en scène) ont changé — le
cours technique, les indices, les commandes d'exploitation et les corrections restent
identiques. Deux exceptions touchent directement un secret : la clé du chiffre de Vigenère
et celle du XOR empilé (toutes deux `VI — Le Trésor du Dragon`) utilisaient le mot
`TAVERNE` ; elles utilisent maintenant `PYRAXIS` (nom du Dragon qui garde ce trésor), avec
les chiffrés recalculés et revérifiés (`scripts/verify_crypto.py`). Le flag du tutoriel
(`welcome`), affiché en clair dans son propre énoncé, a aussi été renommé sans impact
technique. `vulnapp/app.py` (la cible des 10 quêtes "Web/Fichiers", renommée "la lisière
d'Elyndor" dans l'interface) a reçu le même traitement : titres de page, texte de mise en
scène, et retrait du lien vers CTFd (demandé explicitement — la page d'accueil de ce
service ne doit plus pointer vers « un autre CTF »).

## Contraste des widgets CTFd : variables Bootstrap fixées dans les deux sens

CTFd bascule `data-bs-theme` entre `dark` et `light` selon le choix du joueur ou la
préférence système. Tout élément Bootstrap non explicitement stylé par `THEME_CSS` (menus
déroulants, texte « muted », tableaux, badges...) suivait cette bascule, ce qui pouvait
produire du texte clair sur fond clair (ou l'inverse) dès que le thème système ne
correspondait pas aux couleurs bois/parchemin codées en dur. Deux corrections dans
`seed_ctfd.py` : (1) les variables sémantiques Bootstrap (`--bs-body-color`,
`--bs-secondary-color`, `--bs-dropdown-*`, `--bs-table-*`...) sont maintenant fixées pour
les deux états de thème, avec un second jeu de valeurs scoping `#challenge-window` (fond
parchemin clair, donc encre foncée) ; (2) le bouton `Submit` de la fenêtre de quête
(`.btn-outline-secondary`, pensé pour le bois sombre à texte clair) devenait presque
invisible sur le parchemin clair du même modal — corrigé avec une règle plus spécifique
scoping `#challenge-window`.

## Grimoire des Chiffres : 5 quêtes crypto ajoutées, portées de Polygone

Le prototype initial de CHRONOS avait déjà 4 quêtes de cryptographie écrites indépendamment
(César, MD5, Vigenère, RSA factorisable) — une coïncidence thématique avec Polygone, pas un
port (textes et chiffrés différents). Polygone a en réalité **9** quêtes de cryptographie
(`src/lib/challenges/hashTrunc.ts`, `hashExt.ts`, et les entrées `cryptoChallenges` de
`prisma/seed.ts`) ; les 5 manquantes ont été portées :

- **`cr_hashtrunc`** (`hash-trunc` / "Le Sceau Tronqué") et **`cr_hashext`** (`hash-ext` /
  "Le Parchemin Allongé") ne peuvent PAS être vérifiées par un simple calcul côté joueur : un
  hash tronqué accepte N'IMPORTE QUELLE collision (pas forcément la bonne préimage), et une
  forgerie par extension de longueur ne peut être validée que par qui connaît le secret. Ces
  deux quêtes ont donc, comme les quêtes portées "normales", leur propre petit serveur Flask
  (`quests/hash_trunc.py` port 5020, `quests/hash_ext.py` port 5021 — `GET /` publie l'énigme,
  `POST /verify` valide et renvoie le flag), alors que le reste du Grimoire des Chiffres est
  hors ligne.
- **`cr_rsa3`** (`rsa-cuberoot`) et **`cr_rsa_common`** (`rsa-common-modulus`) sont restées
  purement calculables (pas d'oracle) : un module `n` assez grand (généré pour cette occasion,
  voir `scripts/verify_crypto.py`) suffit à garantir que factoriser `n` directement n'est pas
  la voie d'attaque, sans qu'aucune interaction serveur soit nécessaire pour vérifier le calcul.
- **`cr_xor`** existait déjà (XOR à clé répétée, 2 lettres) mais ne correspondait pas à la
  quête `cipher-xor` de Polygone (clé plus longue, 2 encodages empilés par-dessus le XOR,
  crib-dragging sur `flag{`). Le chiffré, la clé et le flag ont été régénérés pour suivre
  fidèlement la mécanique de Polygone plutôt que de faire coexister deux XOR quasi identiques.
- « Module commun » / « module jumeau » : Polygone distingue explicitement deux attaques RSA
  qui portent parfois le même nom dans la littérature — **ne pas les confondre**. `cr_rsa_common`
  porte l'attaque à **facteur premier partagé** entre deux `n` *distincts* (`gcd(n1, n2)` révèle
  `p`) ; l'attaque à module *identique* réutilisé avec deux exposants publics différents pour le
  même message (résolution par Bézout) n'existe pas dans Polygone et n'a pas été ajoutée ici.

## Hints et descriptions : réduction des spoilers (divergence volontaire du format Polygone)

Polygone (comme le prototype initial, voir le dernier paragraphe de ce fichier) affiche ses
commandes d'exploitation exactes, valeurs comprises, directement dans l'énoncé pré-résolution.
Pour plusieurs quêtes dont le cœur de l'exercice est de **deviner ou découvrir une valeur
précise** (`p_idor` : quel id admin ; `p_ssrf_hard` : quel alias DNS ; `p_lfi_easy`/`p_lfi_hard` :
quelle forme de chemin ; `p_session` : quel champ changer ; `p_xss_hard` : quel gestionnaire
d'événement), CHRONOS **diverge délibérément** du format Polygone : l'énoncé garde la théorie
complète et la méthode générique, mais la valeur précise à trouver est retirée de la description
et de l'indice, puis déplacée dans la correction (onglet Explication, visible seulement après
résolution — champ `defense`, préfixé "### Comment le sceau se brise"). Les indices de
plusieurs quêtes Web/Cryptographie du prototype initial (SQLi, XSS, traversal, Vigenère, RSA)
ont été allégés dans le même esprit. La leçon de sécurité enseignée ne change pas — seule la
quantité d'aide donnée AVANT d'avoir cherché change.

## Nommage en double évité

Le prototype initial de CHRONOS avait déjà une quête "Le Sceau Falsifiable"
(cookie de rôle non signé, intranet d'Elyndor). Le dépôt Polygone a une quête
du même nom pour une mécanique proche (cookie JSON non signé). Pour éviter
toute collision de nom dans CTFd, l'originale a depuis été renommée
"L'Apprenti Devenu Maître-Forgeron — Cookie de Rôle Non Signé" (voir la
section suivante sur le reskin fantastique) ; la version portée garde le
nom d'origine "Le Sceau Falsifiable".

## Fonctionnalités du portail Polygone NON portées

Le dépôt d'origine inclut aussi un portail web dédié (`site/`, thème taverne
médiévale déjà présent — l'inspiration directe du thème CHRONOS), un onglet
**Actus sécu** (flux CISA KEV en direct via `news-api/`), et un **indicateur
d'état en temps réel** par poste. CHRONOS réutilise CTFd comme portail
(déjà en place, déjà thématisé) plutôt que ce portail statique séparé — ces
deux fonctionnalités spécifiques au portail n'ont donc pas d'équivalent ici.
Piste pour plus tard : un flux d'actus sécu en page d'accueil CTFd (voir
`seed_ctfd.py`, `INDEX_PAGE`) resterait faisable sans grand changement.

## Format du flag et cours/explication

Contrairement au prototype initial de CHRONOS (explication complète
seulement après résolution), les quêtes portées suivent le format du dépôt
d'origine : le **cours complet** (résumé, sous-types, technique, commandes)
est visible **avant** résolution, dans l'énoncé même de la quête — exactement
comme le portail Polygone l'affichait. Seule la section **Défense** (courte,
quelques lignes) reste verrouillée jusqu'à la résolution, dans l'onglet
Explication. Le prototype initial (10 quêtes recon/intro + Cryptographie)
garde son format d'origine (indice minimal avant, explication complète
après) — un choix de portée assumé, documenté dans le README.
