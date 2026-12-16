"""(Ré)initialise CTFd : supprime la base, configure la plateforme CHRONOS, crée les
comptes, la page d'accueil et les quêtes (2 écritures de flag, 1 potion d'indice
payante, 1 explication visible seulement après résolution).

Usage (depuis le dossier CHRONOS) :  ctfd\\.venv\\Scripts\\python seed_ctfd.py
ATTENTION : efface toute la progression (comptes, résolutions) existante.
Pour ne changer que le style / la page d'accueil, sans toucher aux comptes et
aux résolutions déjà enregistrées :  seed_ctfd.py --style
"""

import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
CTFD_DIR = os.path.join(ROOT, "ctfd")
DB_PATH = os.path.join(CTFD_DIR, "CTFd", "ctfd.db")

# Plugins CHRONOS (connexion automatique, thème) recopiés dans CTFd avant de
# le charger : voir sync_plugins.py.
sys.path.insert(0, ROOT)
from sync_plugins import sync_plugins  # noqa: E402

sync_plugins()

sys.path.insert(0, ROOT)
sys.path.insert(0, CTFD_DIR)
os.chdir(CTFD_DIR)  # CTFd lit/écrit .ctfd_secret_key dans le dossier courant

from challenges_data import CHALLENGES, FLAG_WRAP, FLAGS, VULN_URL, wrapped  # noqa: E402

ADMIN = ("admin", "admin@chronos.local", "Admin123!")
PLAYER = ("joueur", "joueur@chronos.local", "joueur123")

# Coût d'une potion d'indice : 20% de la valeur de la quête (arrondi), sauf la
# quête tutoriel qui est gratuite — c'est volontaire, voir son énoncé : elle
# donne les premiers points de mana pour que personne ne soit bloqué à 0 point
# (CTFd refuse de déverrouiller un indice si le score du joueur est inférieur
# à son coût).
def hint_cost(chal):
    if chal["key"] == "welcome":
        return 0
    return int(round(chal["value"] * 0.2))




# ---------------------------------------------------------------------------
# Page "Les Cours" (nav CTFd, route /cours) : la théorie de chaque catégorie,
# en sous-onglets, avec la liste des quêtes qui l'exercent. Deux blocs par
# catégorie :
#   - "overview"  : toujours visible — définition, mécanisme, sous-types,
#     impact réel. N'importe qui peut la lire, elle ne spoile aucun flag.
#   - "attack"    : la méthodologie d'attaque pas à pas pour CETTE famille.
#     Flouté et cadenassé tant que le joueur n'a pas résolu TOUTES les
#     quêtes associées (vérifié côté client via /api/v1/users/me/solves,
#     voir le <script> en bas de build_course_page()) — assez proche d'un
#     mode d'emploi pour spoiler, donc gardé pour après coup.
# category = clé EXACTE de challenges_data (catégorie CTFd) pour regrouper
# les quêtes ; title = intitulé affiché en onglet, sans allusion fantastique.
# ---------------------------------------------------------------------------
COURSES = [
    {
        "category": "1 — La Forêt des Elfes (Repérage)",
        "title": "1 — Repérage (Reconnaissance)",
        "overview": """**Définition.** La reconnaissance consiste à collecter, sans exploiter aucune faille,
tout ce qu'un site expose sans le savoir ou sans le vouloir. Ce n'est presque jamais "piraté"
au sens strict — juste lu attentivement. C'est pourtant l'étape la plus rentable de tout test
d'intrusion réel : une bonne reconnaissance révèle souvent, à elle seule, des identifiants de
test, des points d'entrée internes, ou la version exacte d'un logiciel vulnérable.

**Sous-types détaillés.**
- **Commentaires HTML/JS laissés par erreur** — `<!-- ... -->`, `// TODO`, des notes de debug,
  des identifiants de test, des URLs internes oubliés par un développeur avant la mise en
  production.
- **`robots.txt`** — fichier de convention qui demande aux moteurs de recherche de ne pas
  indexer certains chemins. Ce n'est **pas** une protection, juste une liste de suggestions que
  n'importe qui peut lire ; lister une page "cachée" dedans revient à en donner l'adresse.
- **En-têtes HTTP** — `Server`, `X-Powered-By` révèlent la pile technique exacte (et donc les
  failles connues pour cette version) ; un en-tête personnalisé peut fuiter une donnée entière.
- **Fichiers et métadonnées oubliés** (hors quêtes CHRONOS, à connaître) : `sitemap.xml`,
  dossier `.git/` exposé (code source + historique complets récupérables), fichiers
  `.env`/`.bak`/`~` laissés sur un serveur web, métadonnées EXIF d'images, pages d'erreur
  verbeuses (stack traces qui révèlent chemins et versions), sous-domaines oubliés (via
  certificats TLS publics, *Certificate Transparency*).

**Pourquoi c'est grave en vrai.** La reconnaissance ne "casse" rien, mais elle fournit presque
toujours la carte nécessaire à toutes les étapes suivantes — c'est pour cela qu'elle ouvre
systématiquement un audit de sécurité professionnel, avant même la première tentative
d'exploitation.""",
        "attack": """**Méthodologie, dans l'ordre.**
1. `Ctrl+U` (ou *View Source*) sur chaque page clé : chercher `<!--`, `TODO`, `FIXME`, des
   chemins ou identifiants en dur.
2. `curl -s https://cible/robots.txt` puis `sitemap.xml` : noter chaque `Disallow`/`Allow` et
   visiter chacun.
3. `curl -i https://cible/` (ou `F12` > Réseau) : lire TOUS les en-têtes de la réponse, pas
   seulement le corps — `Server`, `X-Powered-By`, et tout en-tête qui ne ressemble pas à un
   standard.
4. Si une page affiche une erreur, la provoquer volontairement (paramètre manquant, type
   inattendu) et lire le message complet.
5. Consigner chaque trouvaille avant de passer à la catégorie suivante — la reconnaissance
   nourrit souvent une faille découverte bien plus tard.""",
    },
    {
        "category": "2 — Les Forges Naines (Authentification)",
        "title": "2 — Authentification",
        "overview": """**Définition.** L'authentification répond à la question "qui es-tu ?". Elle échoue
dès que le serveur fait confiance à une information qu'il ne contrôle pas, ou qu'il n'a
aucune limite sur le nombre d'essais.

**Sous-types détaillés.**
- **Vérification côté client** — un mot de passe (ou une condition d'accès) comparé en
  JavaScript, dans le navigateur. Tout code JavaScript envoyé au client peut être lu et modifié
  : ce n'est jamais un contrôle de sécurité, seulement un confort d'interface.
- **Cookie de rôle non signé** — une donnée d'autorisation (`role=guest`) stockée dans un
  cookie **sans signature**. Décoder (Base64, JSON) n'est pas chiffrer : rien n'empêche le
  client de modifier la valeur avant de la renvoyer.
- **Brute force d'authentification** — sans limite de tentatives (*rate limiting*) ni
  verrouillage de compte, un script teste des milliers de mots de passe automatiquement.
  Souvent couplé à une **énumération de comptes** : un message d'erreur différent selon que le
  compte existe ("utilisateur inconnu" vs "mot de passe incorrect") révèle quels comptes
  cibler avant même de bruteforcer.
- **Falsification de session / jeton** — un jeton de session mal signé (secret faible, bug de
  vérification) ou carrément non signé peut être reconstruit avec des droits supérieurs. Pour
  aller plus loin (hors quêtes CHRONOS) : l'attaque *"alg: none"* sur un JWT, qui désactive la
  vérification de signature si le serveur fait confiance à l'en-tête fourni par le client.

**Pourquoi c'est grave en vrai.** Une faille d'authentification mène directement à une prise
de contrôle de compte complète — souvent celui d'un administrateur, ce qui transforme un bug
isolé en compromission totale de l'application.""",
        "attack": """**Méthodologie, dans l'ordre.**
1. Lire tout le JavaScript chargé par la page de connexion (`Ctrl+U`) — chercher une
   comparaison de mot de passe ou une condition d'accès codée en clair.
2. Lister les cookies posés après connexion (`F12` > Application/Stockage). Décoder chacun
   (Base64, puis JSON) : un champ qui ressemble à un rôle ou un id est suspect.
3. Modifier ce champ, ré-encoder dans le même format, renvoyer le cookie modifié — observer si
   le serveur fait confiance au nouveau contenu.
4. Pour un formulaire de connexion sans limite visible : comparer la réponse pour un compte
   existant vs inexistant (message différent ?) avant de lancer une liste de mots de passe.
5. Toujours tester le cas "pas de limite de tentative" avec un petit nombre d'essais d'abord —
   confirmer l'absence de blocage avant d'automatiser à grande échelle.""",
    },
    {
        "category": "3 — Les Ponts du Troll (Contrôle d'accès)",
        "title": "3 — Contrôle d'accès (IDOR / BOLA)",
        "overview": """**Définition.** Un IDOR (*Insecure Direct Object Reference*) survient quand une
application vérifie qu'un utilisateur est connecté, mais pas qu'il a le droit sur l'objet
précis qu'il demande (un profil, un reçu, un enregistrement identifié par un id dans l'URL ou
l'API). C'est la catégorie n°1 de l'OWASP Top 10 2021 (*Broken Access Control*).

**Sous-types détaillés.**
- **Sans authentification du tout** — l'objet est accessible publiquement, et seul l'identifiant
  (souvent séquentiel) "protège" l'accès. Deviner ou incrémenter un id suffit.
- **Authentifié mais non autorisé (escalade horizontale)** — connecté avec un compte normal, un
  id demandé correspondant à UN AUTRE utilisateur de même niveau n'est jamais vérifié contre le
  compte courant.
- **Authentifié mais non autorisé (escalade verticale)** — même défaut, mais l'id atteint
  appartient à un rôle supérieur (administrateur).
- **BOLA avec identifiant imprévisible** (*Broken Object Level Authorization*, OWASP API
  Security Top 10) — l'id est un UUID non devinable. Un id imprévisible **ralentit** la
  découverte, mais ne remplace jamais le contrôle d'autorisation : s'il fuite ailleurs (un
  annuaire public, une réponse qui en révèle trop), l'IDOR fonctionne identiquement.
- **BFLA** (*Broken Function Level Authorization*, à connaître) — variante où ce n'est pas un
  OBJET mais une FONCTION/route entière (ex. une route d'administration) qui manque de contrôle
  de rôle, indépendamment de tout identifiant d'objet.

**Pourquoi c'est grave en vrai.** C'est l'une des failles les plus fréquentes en production,
car chaque nouvelle route doit répéter le même contrôle — l'oubli d'UNE SEULE suffit à exposer
des données d'autres utilisateurs, y compris quand "tout le reste" de l'application est
correctement sécurisé.""",
        "attack": """**Méthodologie, dans l'ordre.**
1. Repérer chaque endroit où un identifiant apparaît : URL (`?id=`, `/profile/<id>`), corps de
   requête JSON, ou en-tête personnalisé.
2. Se connecter avec un compte normal, noter SON propre id, puis changer uniquement ce nombre
   (ou cette chaîne) dans la même requête, sans rien changer d'autre.
3. Observer le code HTTP ET le contenu : un `200` avec des données qui ne sont pas les tiennes
   est le signal (même si ce `200` "aurait dû" être un `403`).
4. Si l'id est un UUID non devinable, chercher où il pourrait fuiter AILLEURS dans
   l'application (un annuaire, une liste, une réponse qui en renvoie plus que nécessaire).
5. Tester systématiquement les routes d'ÉCRITURE (PATCH/PUT/DELETE) avec le même raisonnement
   — une route de lecture protégée ne garantit rien sur une route de modification, et
   inversement.""",
    },
    {
        "category": "4 — Le Camp des Orcs (Injection)",
        "title": "4 — Injection",
        "overview": """**Définition.** Une injection survient quand une application insère une saisie
utilisateur dans un interpréteur (SQL, shell, moteur NoSQL, moteur de template...) ou dans une
page HTML sans la traiter comme une simple donnée. Elle devient alors du CODE pour cet
interpréteur, exécuté avec les droits de l'application.

**Injection SQL — sous-types détaillés.**
- **In-band** — le résultat de l'injection est visible directement dans la réponse, via une
  clause `UNION SELECT` qui ajoute des colonnes d'une autre table, ou via un message d'erreur
  SQL révélateur (*error-based*).
- **Blind booléenne** — le serveur ne renvoie qu'un signal "oui/non" (ex. "Disponible" /
  "Indisponible"). Une condition injectée (`AND substr(secret,1,1)='a'`) se lit caractère par
  caractère en observant laquelle des deux réponses apparaît.
- **Blind temporelle** — même réponse dans tous les cas, mais une fonction `SLEEP(n)` injectée,
  conditionnée par la donnée recherchée, rend le délai de réponse observable et donc
  exploitable.
- **Out-of-band** (à connaître, non couverte par une quête CHRONOS) — le résultat sort par un
  canal complètement différent (ex. une requête DNS déclenchée par la base elle-même), utile
  quand ni le contenu ni le délai ne sont observables.
- **Injection NoSQL** — remplacer une valeur attendue par un **objet** porteur d'un opérateur de
  requête (`{"$ne": null}`, `{"$gt": ""}`, `{"$regex": "..."}`) si le type reçu n'est jamais
  vérifié : l'objet devient une condition au lieu d'une valeur à comparer.

**XSS (Cross-Site Scripting) — sous-types détaillés.**
- **Réfléchie** — le payload vient d'un paramètre de l'URL, vise UNE victime qui clique un lien
  piégé ; rien n'est stocké côté serveur.
- **Stockée** — le payload est sauvegardé (un commentaire, une annonce, un paste) et s'exécute
  pour CHAQUE visiteur qui consulte le contenu, y compris un modérateur ou un bot qui relit le
  contenu signalé — scénario classique de vol de cookie de session.
- **DOM-based** (à connaître) — le payload ne passe jamais par le serveur : du JavaScript côté
  client lit une donnée non fiable (`location.hash`, `document.referrer`) et l'insère dans le
  DOM sans échappement.
- Les défenses se contournent souvent en deux temps : une **liste noire** ne bloque que ce à
  quoi on a pensé (elle oublie des gestionnaires d'événements comme `onfocus`, combinable avec
  `autofocus` pour s'exécuter sans aucun clic) ; une **CSP** mal réglée (`'unsafe-inline'`)
  n'apporte alors rien de plus qu'une liste noire.

**Injection de commande.** Une saisie passée à un shell (`ping -c 1 <saisie>`) permet d'enchaîner
une seconde commande via `;`, `&&`, `||`, un sous-shell (`` ` ``, `$()`).

**Injection de code (PHP).** Pire qu'une commande : une saisie passée à un évaluateur de code du
langage lui-même. En PHP, `eval()`, `assert()` ou `create_function()` exécutent la chaîne reçue
comme du vrai code PHP — et depuis ce code, `system()`, `shell_exec()`, `passthru()`, `exec()` ou
les backticks atteignent le shell. Une "calculatrice" qui fait `eval("return " . $entree . ";")`
donne donc l'exécution de commande complète (`system('cat /flag.txt')`). Même logique que le SSTI,
mais directement dans le langage, sans moteur de template intermédiaire.

**Autres familles d'injection (à connaître, non couvertes par une quête CHRONOS) :** l'injection
SSTI (*Server-Side Template Injection*, un moteur de template évalue une expression fournie par
l'utilisateur comme du code) ; l'injection LDAP (même logique que SQL, contre un annuaire LDAP)
; l'injection XXE (*XML External Entity*, un parseur XML mal configuré résout des entités
externes fournies par l'utilisateur, pouvant lire des fichiers locaux ou déclencher du SSRF).

**Correction universelle.** Pour SQL/NoSQL : requêtes **paramétrées**, jamais de concaténation
— masquer les messages d'erreur ou le résultat ne corrige rien, ça ralentit juste
l'exploitation. Pour XSS : échapper systématiquement à l'affichage, liste **blanche** de
balises/attributs, CSP stricte avec nonce, cookies `HttpOnly`. Pour les commandes : jamais de
shell, un appel direct avec une liste d'arguments (`subprocess.run([...], shell=False)`).""",
        "attack": """**Méthodologie, dans l'ordre.**
1. **Confirmer l'injectabilité** avant toute extraction : une apostrophe, un guillemet, un
   `<script>`, un `;` change-t-il le comportement observable (erreur, délai, contenu, code
   HTTP) ?
2. **SQLi in-band** : trouver le nombre de colonnes (`ORDER BY n`), puis injecter `UNION SELECT`
   avec ce nombre exact de colonnes.
3. **SQLi blind** : écrire une condition dont tu connais déjà la réponse (`'1'='1'` vs
   `'1'='2'`) pour confirmer le canal (booléen ou temporel), puis généraliser avec
   `substr(valeur,position,1)='caractère'` en boucle sur chaque position et chaque caractère
   possible.
4. **NoSQL** : remplacer chaque valeur attendue, une par une, par `{"$ne": null}` puis d'autres
   opérateurs si besoin.
5. **XSS** : commencer par un payload inoffensif qui casse juste le contexte HTML (`<b>test</b>`)
   pour confirmer l'absence d'échappement, puis un payload avec effet observable (`alert()`,
   puis exfiltration vers un point de collecte que tu contrôles).
6. **Commande** : tester chaque séparateur (`;`, `&&`, `||`) avec une commande inoffensive
   (`whoami`, `id`) avant d'aller chercher le fichier ciblé.
7. **Code (PHP)** : d'abord prouver que c'est de l'`eval` et pas un calcul (`phpinfo()` doit
   afficher la version PHP, pas une erreur), PUIS appeler une fonction système
   (`system('cat /flag.txt')`).""",
    },
    {
        "category": "5 — L'Archive des Humains (Fichiers)",
        "title": "5 — Fichiers (LFI / Path Traversal)",
        "overview": """**Définition.** Un LFI (*Local File Inclusion*) / path traversal survient quand un
nom de fichier fourni par l'utilisateur est utilisé directement pour construire un chemin
disque, sans validation.

**Sous-types détaillés.**
- **Traversal classique** — `../` ("dossier parent") permet de remonter d'un dossier à la fois,
  et donc de sortir entièrement du dossier prévu avec assez de répétitions.
- **Piège `os.path.join`** — `os.path.join(base, chemin)` **ignore totalement `base`** si
  `chemin` est un chemin **absolu** (commence par `/`) : aucun `../` n'est même nécessaire. Ce
  comportement est documenté et volontaire côté Python, mais largement méconnu : beaucoup de
  développeurs pensent, à tort, que `os.path.join` "sécurise" un chemin — ce n'est pas sa
  fonction, il ne fait que construire un chemin, jamais le valider.
- **Filtre par retrait, contournable** — un filtre qui *retire* un motif
  (`nom.replace("../", "")`) en une seule passe se laisse tromper par un chevauchement : une
  chaîne comme `....//` redevient `../` après un seul retrait du motif exact.
- **RFI** (*Remote File Inclusion*, à connaître, non couverte par une quête CHRONOS) — variante
  où le chemin accepte une URL complète (`http://...`), permettant d'inclure et d'exécuter du
  code hébergé par l'attaquant, si le langage le permet.
- **Null byte injection** (historique, à connaître) — ajouter un octet nul (`%00`) à la fin d'un
  chemin pouvait, sur de vieux interpréteurs, tronquer la chaîne et contourner une vérification
  d'extension — corrigé dans tous les runtimes modernes, mais toujours cité en référence.

**Upload non restreint → exécution de code.** Un formulaire d'upload qui sert ensuite le fichier
depuis la racine web, et l'interprète selon son extension, permet de déposer un *webshell* : une
page `.php` qui exécute la commande reçue (`<?php system($_GET['c']); ?>`). On la téléverse, on
l'appelle, on a l'exécution de commande. C'est l'une des RCE les plus fréquentes du monde réel.

**Contournement de filtre d'upload.** Les filtres par liste noire sont fragiles : doubles
extensions (`.php.jpg`, `.phtml`, `.php5`), casse (`.PhP`), et surtout **balises héritées** — un
filtre qui ne cherche que `<?` laisse passer la syntaxe `<script language="php"> ... </script>`,
acceptée par PHP 5 et supprimée en PHP 7.0 (RFC *Remove alternative PHP tags*), que le moteur
exécute pourtant encore sur une version qui la supporte. La leçon : une liste blanche (type réel,
stockage hors racine web, renommage) est la seule défense fiable.

**Pourquoi c'est grave en vrai.** Sur un vrai serveur, on lit `/etc/passwd`, des fichiers de
configuration contenant des secrets, des clés privées, ou le code source de l'application
elle-même (qui peut révéler d'autres failles).

**Correction fiable.** Résoudre le chemin réel (`os.path.realpath`) PUIS vérifier qu'il reste
sous le dossier autorisé — jamais l'inverse, et jamais un filtre qui retire des motifs plutôt
que de valider le résultat final. Une liste blanche de noms de fichiers (un identifiant qui
pointe vers un chemin fixe côté serveur) élimine la classe de bug entièrement.""",
        "attack": """**Méthodologie, dans l'ordre.**
1. Confirmer le comportement normal (`?page=fichier_valide.txt`), puis essayer un `../` unique
   pour voir si le comportement change (erreur différente, fichier différent).
2. Essayer un chemin ABSOLU direct (`/etc/passwd`, ou `/flag.txt` dans un bac à sable) — sans
   aucun `../` — pour tester le piège `os.path.join`.
3. Si un filtre bloque `../` littéral : tester le doublement de motifs (`....//`,
   `..././`), l'encodage URL (`%2e%2e%2f`), et vérifier si le filtre tourne en boucle ou en une
   seule passe en observant la différence entre une tentative à 1 niveau et à 2 niveaux de
   répétition.
4. Utiliser toute information de reconnaissance (catégorie 1) disponible : un `robots.txt` ou
   un message d'erreur révèle souvent la position relative des dossiers sensibles.""",
    },
    {
        "category": "6 — Le Trésor du Dragon (Cryptographie)",
        "title": "6 — Cryptographie",
        "overview": """**Encodage ≠ chiffrement.** Base64/hexadécimal transforment des octets en texte
sans aucune clé : reconnaissables à l'œil, réversibles instantanément par quiconque, ils ne
protègent rien — ce sont des représentations, pas un chiffrement.

**Chiffres classiques.**
- **César** décale chaque lettre d'un même rang dans l'alphabet. Seulement 25 décalages
  possibles (26 lettres moins le décalage nul) : une force brute manuelle ou automatisée les
  essaie tous en une fraction de seconde.
- **Vigenère** décale chaque lettre par la lettre correspondante d'une clé répétée en boucle —
  plus résistant à l'œil que César, longtemps surnommé "le chiffre indéchiffrable". Il tombe à
  l'analyse fréquentielle (test de Kasiski pour la longueur de clé, puis fréquence par colonne),
  ou plus vite si le format d'un texte clair attendu est connu : comparer ce début connu au
  début du chiffré révèle directement le début de la clé (**crib-dragging**).
- **XOR à clé répétée** est l'équivalent binaire de Vigenère (sur des octets plutôt que des
  lettres), avec exactement la même faiblesse de crib-dragging. Des encodages empilés (hex,
  Base64) par-dessus un XOR ne changent rien à sa sécurité — ce sont toujours de simples
  représentations à retirer avant d'attaquer la vraie couche chiffrée.
- Le **masque jetable** (*One-Time Pad*) est la seule variante prouvée incassable : une clé
  aussi longue que le message, aléatoire, et jamais réutilisée — impraticable au quotidien,
  mais la référence théorique de tous ces chiffres.

**Hachage.**
- **MD5** (comme SHA-1) est un hash **rapide**, conçu pour l'intégrité de fichiers, pas pour les
  mots de passe : sans sel, une table arc-en-ciel ou une simple recherche par dictionnaire
  retrouve un mot de passe courant instantanément. La défense est un hash **lent et salé** dédié
  aux mots de passe (bcrypt, argon2, scrypt).
- **Hash tronqué** — publier seulement quelques caractères d'un hash complet comme "preuve de
  possession" réduit l'espace de recherche à presque rien (16 bits publiés = 65536 valeurs
  possibles) : n'importe quelle collision sur ce préfixe suffit, pas besoin de retrouver la
  valeur d'origine exacte.
- **Extension de longueur** — construire un MAC "fait maison" `H(secret || message)` avec un
  hash de type Merkle-Damgård (MD5, SHA-1, SHA-256, SHA-512) est vulnérable par construction :
  connaissant UN couple `(message, mac)` valide et la LONGUEUR du secret (jamais sa valeur), on
  peut reprendre le hash final comme nouvel état interne et continuer le calcul pour forger le
  mac d'un message étendu, sans jamais connaître le secret. La défense est **HMAC**
  systématiquement, jamais un hash simple pour un MAC ; les constructions "sponge" (SHA-3,
  BLAKE2/3) n'y sont pas sujettes même en mode `H(secret||message)`.

**RSA.**
- Toute la sécurité dépend de la difficulté à factoriser `n = p × q`. Si `n` est trop petit
  (quelques dizaines de chiffres), un site public comme FactorDB le factorise instantanément ;
  connaissant `p` et `q`, la clé privée complète se reconstruit avec des formules publiques.
- **Petit exposant sans padding (e=3)** — si le message `m` est assez court pour que `m^e` reste
  strictement inférieur à `n`, le chiffré est littéralement `m` à la puissance `e` (sans aucun
  "repli" modulo) : sa racine `e`-ième entière suffit à retrouver `m`, sans factoriser quoi que
  ce soit. Généralisation à connaître : l'attaque de diffusion de Håstad, quand le MÊME message
  est chiffré pour plusieurs destinataires avec le même petit exposant.
- **Facteur premier partagé** — si deux modules RSA distincts partagent un même facteur premier
  (souvent dû à un générateur de nombres aléatoires peu entropique), `gcd(n1, n2)` révèle ce
  facteur instantanément, sans aucun effort de factorisation. (À ne pas confondre avec
  l'attaque dite "module commun", où c'est le MÊME `n` qui est réutilisé avec deux exposants
  publics différents.)
- **Padding oracle** (à connaître, non couverte par une quête CHRONOS) — si un serveur révèle,
  même indirectement (code d'erreur, délai), si un padding déchiffré est valide, un attaquant
  peut déchiffrer un message chiffré bloc par bloc sans jamais connaître la clé.

**Pourquoi c'est grave en vrai.** Un module RSA trop petit ou mal généré, un MAC fait maison
sans HMAC, un hash de mot de passe non salé : ce sont des erreurs qui ont réellement cassé des
systèmes en production — la taille et la construction cryptographique sont toujours le premier
point vérifié par un auditeur.

**Corrections, dans l'ensemble.** Un chiffrement moderne authentifié (AES-GCM, ChaCha20-Poly1305)
avec une clé aléatoire d'au moins 128 bits remplace tous les chiffres classiques. HMAC remplace
tout hash simple utilisé comme MAC. RSA d'au moins 2048 bits (3072+ aujourd'hui) avec un padding
standard (OAEP/PSS) et un générateur cryptographique de qualité — ou, mieux encore, des courbes
elliptiques modernes (Ed25519, X25519) à sécurité équivalente avec des clés bien plus courtes.""",
        "attack": """**Méthodologie, dans l'ordre.**
1. **Identifier la famille** avant tout calcul : alphabet reconnaissable (Base64 : A-Z/a-z/0-9/
   `+`/`/`/`=` ; hexadécimal : seulement 0-9/a-f) ? Structure `n`/`e`/`c` (RSA) ? Texte qui
   ressemble à des lettres décalées (César/Vigenère) ?
2. **Chiffres classiques** : exploiter le format connu d'un flag comme crib — comparer son début
   attendu au début du chiffré pour en déduire directement le début de la clé (Vigenère, XOR),
   ou tester les 25 décalages (César).
3. **RSA** : regarder la taille de `n` en premier. Quelques dizaines de chiffres → factoriser
   (FactorDB). `e` petit (3) avec un `n` trop grand pour factoriser → tenter la racine entière
   de `c`. Deux `n` différents fournis ensemble → tenter `gcd(n1, n2)`.
4. **Hash** : un hash complet et salé est hors de portée — vérifier d'abord s'il est tronqué, non
   salé, ou utilisé comme MAC sans HMAC avant de chercher à "le casser" directement.
5. Utiliser les bons outils pour chaque étape : CyberChef pour les encodages/César/XOR/Vigenère,
   un script Python (`pow`, `math.gcd`, `hashlib`) pour tout calcul RSA ou hash, jamais un calcul
   à la main pour de grands nombres.""",
    },
    {
        "category": "7 — Les Voies du Sorcier (SSRF)",
        "title": "7 — SSRF (Server-Side Request Forgery)",
        "overview": """**Définition.** Un SSRF survient quand une fonctionnalité serveur (aperçu de lien,
génération de miniature, webhook, service de conversion de document...) effectue une requête
HTTP vers une URL fournie par l'utilisateur. Le serveur a souvent accès à des ressources que
l'attaquant n'a pas directement — en lui faisant demander CETTE ressource à sa place, l'attaquant
pivote à travers lui.

**Sous-types détaillés.**
- **SSRF non restreint** — aucune limite de schéma ni d'hôte : n'importe quelle URL, y compris
  vers un service interne jamais exposé publiquement, est acceptée.
- **Mauvaise hypothèse sur les adresses locales** — `127.0.0.1` ne signifie pas "privé" ou
  "sécurisé", seulement "cette même machine, quel que soit le code qui pose la question" ; un
  service qui n'écoute que la boucle locale, pensant être protégé, est atteint directement par
  un SSRF émis depuis cette même machine.
- **Liste noire de noms d'hôte, contournable** — bloquer des noms connus (`internal`,
  `localhost`, `127.0.0.1`...) ne protège que contre ce qu'elle connaît : un alias DNS hérité,
  jamais retiré après un renommage de service, atteint exactement la même ressource sans
  figurer dans la liste.
- **Blind SSRF** (à connaître) — la réponse de la requête pivotée n'est jamais renvoyée au
  client ; seul le fait qu'une requête ait eu lieu (via un délai, un journal, un canal externe)
  confirme la faille.
- **Métadonnées cloud** (à connaître, contexte réel important) — sur les plateformes cloud
  (AWS, GCP, Azure), chaque machine virtuelle expose un service de métadonnées à une adresse
  fixe non routable publiquement (`169.254.169.254`) qui peut livrer des identifiants
  temporaires. Une faille SSRF qui atteint cette adresse peut donc voler des accès cloud
  entiers — c'est le mécanisme exact de la fuite de données Capital One (2019), l'un des
  incidents SSRF les plus documentés.

**Pourquoi c'est grave en vrai.** Un SSRF transforme une fonctionnalité anodine en un pivot vers
tout le réseau interne de l'hébergeur — bases de données, API d'administration, services cloud —
sans qu'aucun pare-feu périmétrique classique ne le voie venir, puisque la requête part du
serveur lui-même, pas de l'attaquant.

**Correction.** Liste **blanche** stricte de destinations autorisées pour toute requête
sortante serveur — jamais de liste noire. Résoudre le nom en adresse IP et vérifier CETTE
adresse contre les plages privées (un alias DNS ne change jamais l'IP réelle). Désactiver les
redirections HTTP automatiques. Segmentation réseau réelle en défense en profondeur, jamais un
seul filtre applicatif.""",
        "attack": """**Méthodologie, dans l'ordre.**
1. Repérer toute fonctionnalité qui semble faire une requête depuis le serveur (aperçu, import
   par URL, webhook, conversion) ; confirmer avec une URL externe anodine et vérifier qu'elle
   est bien allée la chercher.
2. Essayer `127.0.0.1` et les ports courants, puis les noms d'hôte internes probables (le nom
   du service, une variante évidente).
3. Si un filtre bloque les noms/IPs évidents : chercher un alias DNS hérité, une variante
   d'écriture, une IP encodée différemment (décimal, octal, hexadécimal, IPv6 `[::1]`).
4. Si aucune réponse n'est visible (SSRF "blind") : observer un délai de réponse anormal, ou
   tout canal de sortie indirect (journal, webhook de notification) comme preuve.
5. Ne jamais confondre "le service ne répond pas visiblement" avec "la requête n'a pas eu lieu"
   — un SSRF aveugle reste une faille réelle.""",
    },
]


import re as _re


def _course_inline(text):
    """Un sous-ensemble minimal de markdown -> HTML (gras, italique, code) --
    écrit à la main plutôt que délégué au moteur markdown de CTFd, car ce
    contenu est enveloppé dans des <div> bruts (onglets, cadenas) : un bloc
    HTML brut n'est pas réinterprété comme markdown à l'intérieur."""
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = _re.sub(r"`([^`]+?)`", r"<code>\1</code>", text)
    text = _re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = _re.sub(r"(?<!\*)\*([^*]+?)\*(?!\*)", r"<em>\1</em>", text)
    return text


def _course_boxify(html):
    """Transforme la prose d'un aperçu de cours (overview) en deux blocs visuels :
    le premier paragraphe ("Définition.") devient un encart en évidence, et la
    liste qui suit le paragraphe "Sous-types" devient une grille de fiches,
    plutôt qu'un bloc de texte uniforme."""
    html = _re.sub(r"^<p>", '<p class="course-definition">', html, count=1)

    def _grid(match):
        items = _re.sub(r"<li>", '<li class="subtype-card">', match.group(3))
        # le titre d'une fiche = le gras ou le code qui ouvre l'élément
        items = _re.sub(r'(<li class="subtype-card">)<(strong|code)>(.*?)</\2>',
                        r'\1<\2 class="subtype-title">\3</\2>', items)
        return match.group(1) + '<ul class="course-subtypes-grid">' + items + match.group(4)

    html = _re.sub(
        r"(<p><strong>[^<]*ous-types[^<]*</strong>[^<]*</p>)(<ul>)(.*?)(</ul>)",
        _grid,
        html,
        flags=_re.S,
    )
    return html


def _course_md_to_html(md, boxed=False):
    blocks = _re.split(r"\n\s*\n", md.strip())
    out = []
    for block in blocks:
        lines = [l.strip() for l in block.strip().split("\n") if l.strip()]
        if not lines:
            continue
        groups = []
        current_type, current = None, []
        for l in lines:
            if _re.match(r"^-\s", l):
                t = "ul"
            elif _re.match(r"^\d+\.\s", l):
                t = "ol"
            elif current_type in ("ul", "ol") and current:
                # suite d'un élément de liste coupé sur plusieurs lignes
                current[-1] += " " + l
                continue
            else:
                t = "p"
            if t != current_type and current:
                groups.append((current_type, current))
                current = []
            current_type, current = t, current + [l]
        if current:
            groups.append((current_type, current))
        for t, grp in groups:
            if t == "ul":
                items = "".join(f"<li>{_course_inline(l[2:].strip())}</li>" for l in grp)
                out.append(f"<ul>{items}</ul>")
            elif t == "ol":
                stripped = [_re.sub(r"^\d+\.\s*", "", l) for l in grp]
                items = "".join(f"<li>{_course_inline(l)}</li>" for l in stripped)
                out.append(f"<ol>{items}</ol>")
            else:
                out.append(f"<p>{_course_inline(' '.join(grp))}</p>")
    html = "".join(out)
    if boxed:
        html = _course_boxify(html)
    return html


def build_course_page():
    """HTML brut généré en Python (pas de markdown) : onglets par catégorie,
    et un bloc "méthodologie d'attaque" flouté + cadenassé par catégorie,
    débloqué côté client (JS, /api/v1/users/me/solves) une fois TOUTES les
    quêtes associées résolues par le joueur connecté."""
    import json as _json
    import urllib.parse as _urllib_parse

    by_cat = {}
    for c in CHALLENGES:
        by_cat.setdefault(c["category"], []).append(c["name"])

    tabs, panels = [], []
    for i, course in enumerate(COURSES):
        names = by_cat.get(course["category"], [])
        tab_id = f"course-panel-{i}"
        active = " active" if i == 0 else ""
        # "1 — Repérage (Reconnaissance)" : numéro du royaume à part, pour la
        # pastille colorée (data-cat = même teinte que sur l'accueil et les défis).
        num, label = course["title"].split(" — ", 1)
        tabs.append(
            f'<button type="button" class="course-tab-btn{active}" data-cat="{num}" data-target="{tab_id}">'
            f'<span class="cx-num">{num}</span><span>{label}</span></button>'
        )
        quest_items = "".join(
            f'<li><a class="course-quest-link" href="/challenges?open_challenge={_urllib_parse.quote(n)}">{n}</a></li>'
            for n in names
        )
        panels.append(
            f"""<div id="{tab_id}" class="course-panel{active}" data-cat="{num}">
  <h2><span class="cx-num">{num}</span>{label}</h2>
  {_course_md_to_html(course["overview"], boxed=True)}
  <p><strong>Quêtes associées :</strong></p>
  <ul>{quest_items}</ul>
  <div class="course-gated locked" data-quests='{_json.dumps(names, ensure_ascii=False)}'>
    <h3>Méthodologie d'attaque</h3>
    <div class="course-attack-content">{_course_md_to_html(course["attack"])}</div>
    <div class="course-lock-overlay">
      <span class="lock-icon" aria-hidden="true"></span>
      <p>Résous d'abord les quêtes associées ci-dessus pour débloquer la méthodologie
      d'attaque détaillée de cette catégorie.</p>
    </div>
  </div>
</div>"""
        )

    script = """<script>
(function(){
  document.querySelectorAll(".course-tab-btn").forEach(function(btn){
    btn.addEventListener("click", function(){
      document.querySelectorAll(".course-tab-btn").forEach(function(b){ b.classList.remove("active"); });
      document.querySelectorAll(".course-panel").forEach(function(p){ p.classList.remove("active"); });
      btn.classList.add("active");
      document.getElementById(btn.getAttribute("data-target")).classList.add("active");
    });
  });
  fetch("/api/v1/users/me/solves", {credentials: "same-origin", headers: {"Accept": "application/json"}})
    .then(function(r){ return r.ok ? r.json() : null; })
    .then(function(data){
      if (!data || !data.success) return;
      var solved = new Set(data.data.map(function(s){ return s.challenge && s.challenge.name; }));
      document.querySelectorAll(".course-gated").forEach(function(el){
        var required = [];
        try { required = JSON.parse(el.getAttribute("data-quests") || "[]"); } catch (e) {}
        if (required.length > 0 && required.every(function(n){ return solved.has(n); })) {
          el.classList.remove("locked");
        }
      });
    })
    .catch(function(){});
})();
</script>"""

    return f"""<div class="chronos-home chronos-courses">
  <h1>Les Cours</h1>
  <p class="chronos-sub">La théorie de chaque royaume : ce qu'est la faille, ses variantes et
  son impact réel. Lis-la avant d'attaquer. La <strong>méthodologie d'attaque</strong> se débloque
  quand toutes les quêtes du royaume sont résolues, et la correction de chaque quête reste dans
  son onglet <strong>Solution</strong>.</p>
  <nav class="course-tabs">{"".join(tabs)}</nav>
  {"".join(panels)}
</div>
{script}"""


# Injecté dans toutes les pages CTFd (config « theme_header »). Le thème « core »
# de CTFd reste intact (pas de build front, pas de Node/Yarn) : tout l'habillage
# vit dans le plugin chronos_theme (plugins/chronos_theme/assets/ : CSS, JS,
# polices auto-hébergées), qui sert ces fichiers sous /plugins/chronos_theme/.
# Le paramètre ?v= change dès que le contenu change, pour que le navigateur ne
# garde pas une vieille version en cache après un « seed_ctfd.py --style ».
def _theme_header():
    import hashlib

    assets = os.path.join(ROOT, "plugins", "chronos_theme", "assets")
    digest = hashlib.sha1()
    for name in ("chronos.css", "chronos.js"):
        with open(os.path.join(assets, name), "rb") as fh:
            digest.update(fh.read())
    v = digest.hexdigest()[:10]
    base = "/plugins/chronos_theme/assets"
    return (
        f'<link rel="preload" href="{base}/fonts/bodoni-moda-latin.woff2" as="font" type="font/woff2" crossorigin>\n'
        f'<link rel="preload" href="{base}/fonts/hanken-grotesk-latin.woff2" as="font" type="font/woff2" crossorigin>\n'
        f'<link rel="stylesheet" href="{base}/chronos.css?v={v}">\n'
        f'<script defer src="{base}/chronos.js?v={v}"></script>\n'
    )


THEME_HEADER = _theme_header()


# ---------------------------------------------------------------------------
# Page d'accueil. Elle doit dire en quelques secondes à un débutant quoi faire :
# le cadran de Chronos (8 royaumes = 8 heures, l'aiguille pointe le prochain),
# un bouton Commencer/Continuer, les 3 gestes du jeu, et le parcours royaume
# par royaume avec la faille réelle de chacun. Généré depuis CHALLENGES pour
# rester juste si une quête est ajoutée ; la progression (cadran, compteurs,
# bouton Continuer) est remplie côté client par chronos.js via l'API CTFd.
# ---------------------------------------------------------------------------
import math as _math
import urllib.parse as _urllib_parse_home
import re as _re_home
from html import escape as _esc

_CAT_RE = _re_home.compile(r"^(\d+)\s*—\s*(.*?)\s*\(([^)]*)\)\s*$")
_DIFF_ORDER = ["Tutoriel", "Facile", "Normal", "Difficile"]


def _realms():
    """Catégories dans l'ordre (0 à 7) : numéro, nom, thème réel, quêtes."""
    realms = {}
    for c in CHALLENGES:
        num, name, topic = _CAT_RE.match(c["category"]).groups()
        r = realms.setdefault(num, {"num": num, "name": name, "topic": topic, "quests": []})
        r["quests"].append(c)
    return [realms[k] for k in sorted(realms, key=int)]


def _flaws(quests, limit=4):
    """Failles réelles d'un royaume, tirées du suffixe « — Faille » des noms."""
    seen = []
    for q in quests:
        if q["key"] == "welcome":
            # la quête 0 n'a pas de faille : on dit ce qu'elle enseigne (même libellé que chronos.js)
            seen.append("Règles et format du flag")
            continue
        if " — " not in q["name"]:
            continue
        flaw = _re_home.sub(r"\s*\((Facile|Difficile)[^)]*\)", "", q["name"].split(" — ", 1)[1]).strip()
        if flaw not in seen:
            seen.append(flaw)
    more = len(seen) > limit
    return " · ".join(seen[:limit]) + (" …" if more else "")


def _dial_svg(realms):
    ticks = []
    for i in range(120):
        a = _math.radians(i * 3 - 90)
        major = i % 15 == 0
        r1 = 230 if major else 240
        ticks.append(
            f'<line class="tick{" major" if major else ""}" x1="{r1 * _math.cos(a):.1f}" y1="{r1 * _math.sin(a):.1f}" '
            f'x2="{250 * _math.cos(a):.1f}" y2="{250 * _math.sin(a):.1f}"/>'
        )
    nodes = []
    arc_len = 2 * _math.pi * 33
    for i, r in enumerate(realms):
        a = _math.radians(i * 45 - 90)
        x, y = 184 * _math.cos(a), 184 * _math.sin(a)
        lx, ly = 270 * _math.cos(a), 270 * _math.sin(a)
        anchor = "middle" if abs(_math.cos(a)) < 0.3 else ("start" if _math.cos(a) > 0 else "end")
        title = f'{r["num"]} — {r["topic"]}'
        nodes.append(
            f'<g class="realm" data-cat="{r["num"]}" style="--i:{i}" tabindex="0" role="link" '
            f'aria-label="Royaume {_esc(title)} : voir ses quêtes">'
            f'<title data-base="{_esc(title)}">{_esc(title)}</title>'
            f'<g transform="translate({x:.1f} {y:.1f})">'
            f'<circle class="node" r="27"/>'
            f'<circle class="arc" r="33" data-len="{arc_len:.1f}" stroke-dasharray="{arc_len:.1f}" stroke-dashoffset="{arc_len:.1f}"/>'
            f'<text class="num">{r["num"]}</text></g>'
            f'<text class="label" x="{lx:.1f}" y="{ly + 4:.1f}" style="text-anchor:{anchor}">{_esc(r["topic"])}</text>'
            f"</g>"
        )
    return (
        '<svg class="cx-dial" viewBox="-400 -300 800 600" role="img" '
        'aria-label="Cadran de Chronos : les 8 royaumes de quêtes, l’aiguille indique le prochain">'
        f'<circle class="ring draw" r="250" style="--len:1571"/>'
        f'<circle class="ring-faint" r="212"/>'
        f'<g class="spin-slow">{"".join(ticks)}</g>'
        '<g class="spin-rev"><circle class="ring" r="120" stroke-dasharray="2 9" stroke-opacity=".5"/>'
        '<circle class="ring-faint" r="92"/></g>'
        f'<circle class="ring draw" r="150" style="--len:943" stroke-opacity=".25"/>'
        f'{"".join(nodes)}'
        '<g class="hand"><line y1="22" y2="-140"/><path d="M0 -158 L7 -138 L-7 -138 Z"/></g>'
        '<circle class="hub-ring" r="11"/><circle class="hub" r="4.5"/>'
        "</svg>"
    )


_ICON_ARROW = '<svg viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="M4 10h11M11 5l5 5-5 5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
_ICON_SCROLL = '<svg viewBox="0 0 28 28" fill="none" aria-hidden="true"><path d="M7 5h13a2 2 0 0 1 2 2v14a3 3 0 0 1-3 3H8" stroke="currentColor" stroke-width="1.5"/><path d="M8 24a3 3 0 0 1-3-3V7a2 2 0 0 1 2-2" stroke="currentColor" stroke-width="1.5"/><path d="M10 10h8M10 14h8M10 18h5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>'
_ICON_LENS = '<svg viewBox="0 0 28 28" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="7" stroke="currentColor" stroke-width="1.5"/><path d="M17.5 17.5L24 24" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><path d="M10 9.5L8 12l2 2.5M14 9.5l2 2.5-2 2.5" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
_ICON_FLAG = '<svg viewBox="0 0 28 28" fill="none" aria-hidden="true"><path d="M7 25V4" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/><path d="M7 5h14l-3 4.5L21 14H7" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>'
_ICON_PICK = '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M3 21l9-9" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/><path d="M12 12c2.5-4 6-5 9-4-2 .5-3.2 2-4 4m-5 0c-2-2.5-1.5-6 .5-8 .5 2 2 3.2 4.5 4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
_ICON_SHIELD = '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M12 3l8 3v6c0 4.5-3.4 8.2-8 9-4.6-.8-8-4.5-8-9V6z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/><path d="M8.5 12l2.5 2.5 4.5-5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def build_index_page():
    realms = _realms()
    total = len(CHALLENGES)
    tutorial = next(c for c in CHALLENGES if c["key"] == "welcome")
    start_href = "/challenges?open_challenge=" + _urllib_parse_home.quote(tutorial["name"])
    letters = "".join(f'<span style="--i:{i}" aria-hidden="true">{ch}</span>' for i, ch in enumerate("CHRONOS"))

    rows = []
    for r in realms:
        diffs = sorted({q["difficulty"] for q in r["quests"]}, key=_DIFF_ORDER.index)
        span = diffs[0] if len(diffs) == 1 else f"{diffs[0]} → {diffs[-1]}"
        n = len(r["quests"])
        rows.append(
            f'<li class="cx-realm" data-cat="{r["num"]}"><a href="/challenges#royaume-{r["num"]}">'
            f'<span class="cx-realm-num">{r["num"]}</span>'
            f'<span class="cx-realm-name">{_esc(r["name"])}<span class="cx-realm-topic">{_esc(r["topic"])}</span></span>'
            f'<span class="cx-realm-flaws">{_esc(_flaws(r["quests"]))}</span>'
            f'<span class="cx-realm-count"><span data-realm-solved>0</span> / {n} quête{"s" if n > 1 else ""} · {span}'
            f'<span class="cx-track"><span></span></span></span>'
            f'<span class="cx-realm-arrow">{_ICON_ARROW}</span></a></li>'
        )

    return f"""<div class="cx-home">
  <section class="cx-hero">
    <div class="cx-hero-text">
      <h1 class="cx-wordmark" aria-label="CHRONOS">{letters}</h1>
      <p class="cx-lede">Apprends le hacking éthique en cassant <strong>{total} failles réelles</strong>,
      une quête à la fois. Tout tourne sur ta machine&nbsp;: pas de compte, pas de risque.</p>
      <div class="cx-actions">
        <a class="cx-btn cx-btn-primary" id="cx-start" href="{start_href}"><span>Commencer la quête 0</span>{_ICON_ARROW}</a>
        <a class="cx-btn cx-btn-ghost" href="/cours">Lire les cours</a>
      </div>
      <div class="cx-progress" hidden>
        <div class="cx-progress-label"><span><strong data-solved>0</strong> / <span data-total>{total}</span> quêtes résolues</span><span><strong data-score>0</strong> points</span></div>
        <div class="cx-track"><span></span></div>
      </div>
    </div>
    <div class="cx-dial-wrap">{_dial_svg(realms)}
      <p class="cx-dial-caption" hidden>Prochain royaume&nbsp;: <strong data-next></strong></p></div>
  </section>

  <section class="cx-section" aria-labelledby="cx-how">
    <h2 id="cx-how">Comment on joue</h2>
    <p class="cx-intro">Chaque quête cache une vraie faille dans une petite application locale.
    Trois gestes, toujours les mêmes&nbsp;:</p>
    <ol class="cx-steps cx-reveal">
      <li class="cx-step">
        <div class="cx-step-badge">{_ICON_SCROLL}<b>1</b></div>
        <h3>Ouvre une quête</h3>
        <p>Dans <a href="/challenges">Les Défis</a>, clique une carte. L’énoncé te donne
        la <strong>cible</strong> (une page locale, ex. <code>{VULN_URL}</code>) et ce qu’il faut trouver.</p>
      </li>
      <li class="cx-step">
        <div class="cx-step-badge">{_ICON_LENS}<b>2</b></div>
        <h3>Trouve la faille</h3>
        <p>Explore la cible dans ton navigateur. Bloqué&nbsp;? Lis <a href="/cours">le cours</a>
        du royaume, ou bois une potion d’indice (elle coûte quelques points).</p>
      </li>
      <li class="cx-step">
        <div class="cx-step-badge">{_ICON_FLAG}<b>3</b></div>
        <h3>Soumets le flag</h3>
        <p>Le secret ressemble à <code>{FLAG_WRAP}{{...}}</code>. Colle-le dans la quête&nbsp;: tu gagnes
        les points et l’onglet <strong>Solution</strong> s’ouvre pour comprendre la correction.</p>
      </li>
    </ol>
  </section>

  <section class="cx-section" aria-labelledby="cx-route">
    <h2 id="cx-route">Le parcours, royaume par royaume</h2>
    <p class="cx-intro">Suis l’ordre&nbsp;: chaque royaume enseigne une famille de failles,
    du simple repérage jusqu’au pivot réseau.</p>
    <ol class="cx-realms cx-reveal">{"".join(rows)}</ol>
    <p class="cx-golden">{_ICON_SHIELD}<span><strong>Règle d’or.</strong> On n’attaque que les cibles
    d’entraînement de CHRONOS (<code>127.0.0.1</code>), jamais un vrai site sans autorisation écrite.
    <button type="button" class="cx-link-btn" data-open-rules>Revoir les trois règles</button></span></p>
  </section>

  <section class="cx-section" aria-labelledby="cx-chantier">
    <div class="cx-chantier">
      <span class="cx-chantier-tag">Chantier en cours</span>
      <div class="cx-chantier-head">
        <span class="cx-chantier-icon">{_ICON_PICK}</span>
        <div>
          <h2 id="cx-chantier">Le Bastion Binaire</h2>
          <p>Un nouveau royaume se construit : des <strong>vulnérabilités applicatives
          hors-navigateur</strong>. Ici, on te fera <strong>télécharger un fichier</strong> (un
          binaire, une archive), puis tu l'ouvriras et l'analyseras toi-même.</p>
        </div>
      </div>
      <ul class="cx-chantier-list">
        <li>Rétro-ingénierie (lire un binaire, retrouver la logique cachée)</li>
        <li>Dépassement de tampon (<em>buffer overflow</em>)</li>
        <li>Analyse de format de fichier et de protocole</li>
        <li>Débogage et <em>patching</em> de binaire</li>
      </ul>
      <p class="cx-chantier-foot">Pas encore jouable : aucune de ces quêtes ne compte dans ton
      score pour l'instant. Reviens bientôt — le royaume s'ouvrira quand les sceaux seront posés.</p>
    </div>
  </section>
</div>"""


INDEX_PAGE = build_index_page()
CTF_DESCRIPTION = (
    "CHRONOS — plateforme d'entraînement au hacking éthique, 100 % locale : "
    f"{len(CHALLENGES)} failles réelles à casser, une quête à la fois."
)


def build_description(c):
    footer = (
        f"\n\n**Difficulté :** {c['difficulty']}  ·  **Format du flag :** "
        f"`{FLAG_WRAP}{{...}}` (seule la partie entre accolades est vérifiée)."
    )
    if c.get("path"):
        url = VULN_URL + c["path"]
        return f"{c['description']}\n\n**Cible :** [{url}]({url}){footer}"
    if c.get("base_url"):
        url = c["base_url"]
        return f"{c['description']}\n\n**Cible :** [{url}]({url}){footer}"
    return f"{c['description']}{footer}"


def _insert_challenge(c, db, Challenges, Flags, Hints, Solutions, Tags):
    """Crée UNE quête (challenge + 2 flags + indice + explication + tag) dans la
    session courante. Partagé par main() (reconstruction totale) et
    sync_challenges() (ajout sans effacer la progression)."""
    chal = Challenges(
        name=c["name"],
        description=build_description(c),
        value=c["value"],
        category=c["category"],
        type="standard",
        state="visible",
    )
    db.session.add(chal)
    db.session.flush()
    # Deux écritures acceptées : l'enveloppe complète, et la partie entre
    # accolades seule — c'est elle qui fait foi (voir challenges_data.py).
    db.session.add(Flags(challenge_id=chal.id, type="static", content=wrapped(c["key"]), data=""))
    db.session.add(Flags(challenge_id=chal.id, type="static", content=FLAGS[c["key"]], data=""))
    db.session.add(Hints(challenge_id=chal.id, title="Potion d'indice", content=c["hint"], cost=hint_cost(c)))
    db.session.add(Solutions(challenge_id=chal.id, content=c.get("defense", c.get("solution")), state="solved"))
    db.session.add(Tags(challenge_id=chal.id, value=c["difficulty"]))


def sync_challenges():
    """Ajoute les quêtes de CHALLENGES absentes de la base, SANS rien effacer :
    la progression (comptes, résolutions, score) est préservée. Idempotent —
    relancer ne crée aucun doublon. Met aussi à jour le style et les pages.
    Usage :  seed_ctfd.py --sync
    """
    from CTFd import create_app
    from CTFd.cache import cache
    from CTFd.models import (
        Challenges,
        Flags,
        Hints,
        Pages,
        Solutions,
        Tags,
        db,
    )
    from CTFd.utils import set_config

    app = create_app()
    with app.app_context():
        existing = {name for (name,) in db.session.query(Challenges.name).all()}
        added = 0
        for c in CHALLENGES:
            if c["name"] in existing:
                continue
            _insert_challenge(c, db, Challenges, Flags, Hints, Solutions, Tags)
            added += 1
        # Style et pages suivent le code courant (sans toucher aux résolutions).
        set_config("ctf_name", "CHRONOS")
        set_config("ctf_description", CTF_DESCRIPTION)
        set_config("theme_header", THEME_HEADER)
        idx = Pages.query.filter_by(route="index").first()
        if idx:
            idx.content = INDEX_PAGE
        cours = Pages.query.filter_by(route="cours").first()
        if cours:
            cours.content = build_course_page()
        else:
            db.session.add(Pages(title="Les Cours", route="cours", content=build_course_page(), draft=False))
        db.session.commit()
        cache.clear()
        total = db.session.query(Challenges.name).count()
        print(f"Sync terminé : {added} quête(s) ajoutée(s), {total} au total (progression préservée).")


def main():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    from CTFd import create_app
    from CTFd.cache import cache
    from CTFd.constants.config import ConfigTypes
    from CTFd.constants.themes import DEFAULT_THEME
    from CTFd.models import (
        Admins,
        Challenges,
        Flags,
        Hints,
        Pages,
        Solutions,
        Tags,
        Users,
        db,
    )
    from CTFd.utils import set_config

    app = create_app()
    with app.app_context():
        set_config("ctf_name", "CHRONOS")
        set_config(
            "ctf_description",
            CTF_DESCRIPTION,
        )
        set_config("user_mode", "users")
        set_config("ctf_theme", DEFAULT_THEME)
        set_config(ConfigTypes.CHALLENGE_VISIBILITY, "private")
        set_config(ConfigTypes.REGISTRATION_VISIBILITY, "public")
        set_config(ConfigTypes.SCORE_VISIBILITY, "public")
        set_config(ConfigTypes.ACCOUNT_VISIBILITY, "public")
        set_config("verify_emails", False)
        set_config("start", None)
        set_config("end", None)
        set_config("freeze", None)
        set_config("setup", True)
        set_config("theme_header", THEME_HEADER)
        # CHRONOS est un outil d'entraînement solo auto-hébergé, pas une compétition
        # live : la limite anti-bruteforce par défaut de CTFd (10 essais ratés/min,
        # tous challenges confondus) est trop stricte pour quelqu'un qui teste
        # plusieurs charges XSS/SQLi d'affilée. On la relève, sans la supprimer.
        set_config("incorrect_submissions_per_min", 40)

        db.session.add(Admins(name=ADMIN[0], email=ADMIN[1], password=ADMIN[2], type="admin", hidden=True))
        db.session.add(Users(name=PLAYER[0], email=PLAYER[1], password=PLAYER[2], verified=True))
        db.session.add(Pages(title="CHRONOS", route="index", content=INDEX_PAGE, draft=False))
        # route != "index" : apparaît automatiquement dans la barre de navigation CTFd
        # (voir CTFd/utils/config/pages.py get_pages() et plugins.py get_user_page_menu_bar()).
        db.session.add(Pages(title="Les Cours", route="cours", content=build_course_page(), draft=False))

        for c in CHALLENGES:
            _insert_challenge(c, db, Challenges, Flags, Hints, Solutions, Tags)

        db.session.commit()
        cache.clear()
        print(f"CHRONOS initialisé : {len(CHALLENGES)} quêtes.")
        print(f"  admin  : {ADMIN[0]} / {ADMIN[2]}")
        print(f"  joueur : {PLAYER[0]} / {PLAYER[2]}")


def apply_style():
    """Met à jour le style et la page d'accueil SANS effacer la progression."""
    from CTFd import create_app
    from CTFd.cache import cache
    from CTFd.models import Pages, db
    from CTFd.utils import set_config

    app = create_app()
    with app.app_context():
        set_config("ctf_name", "CHRONOS")
        set_config("ctf_description", CTF_DESCRIPTION)
        set_config("theme_header", THEME_HEADER)
        Pages.query.filter_by(route="index").first().content = INDEX_PAGE
        cours = Pages.query.filter_by(route="cours").first()
        if cours:
            cours.content = build_course_page()
        else:
            db.session.add(Pages(title="Les Cours", route="cours", content=build_course_page(), draft=False))
        db.session.commit()
        cache.clear()
        print("Style, page d'accueil et page des cours mis à jour.")


if __name__ == "__main__":
    if "--style" in sys.argv:
        apply_style()
    elif "--sync" in sys.argv:
        sync_challenges()
    else:
        main()
