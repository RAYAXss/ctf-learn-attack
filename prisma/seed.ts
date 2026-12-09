import { createHash } from "crypto";
import bcrypt from "bcryptjs";
import { db } from "@/lib/db";

function fh(flag: string): string {
  return createHash("sha256").update(flag.trim()).digest("hex");
}

async function hash(password: string) {
  return bcrypt.hash(password, 12);
}

type ChallengeSeed = {
  slug: string;
  title: string;
  attackType: string;
  difficulty: "FACILE" | "NORMAL" | "DIFFICILE";
  points: number;
  tagline: string;
  summary: string;
  subtypes: string;
  body: string;
  defense: string;
  hint: string;
  flag: string;
  playPath?: string;
  order: number;
};

async function main() {
  console.log("🌲 Nettoyage des fixtures CHRONOS...");
  await db.challengeProgress.deleteMany();
  await db.challenge.deleteMany();
  await db.category.deleteMany();
  await db.xssLeak.deleteMany();
  await db.xssPetition.deleteMany();
  await db.lfiVirtualFile.deleteMany();
  await db.idorReceipt.deleteMany();
  await db.idorAccount.deleteMany();
  await db.bruteforceAccount.deleteMany();
  await db.sessionDemoAccount.deleteMany();
  await db.shopProduct.deleteMany();
  await db.shopSecret.deleteMany();
  await db.shopAccount.deleteMany();
  await db.blindSku.deleteMany();
  await db.couponCode.deleteMany();
  await db.nosqlAccount.deleteMany();

  console.log("🗂️ Catégories...");
  const [crypto, injection, acces, auth] = await Promise.all([
    db.category.create({
      data: { slug: "crypto", label: "Cryptographie", icon: "🔐", color: "#9b7bd4", order: 0 },
    }),
    db.category.create({
      data: { slug: "injection", label: "Injections", icon: "💉", color: "#c0603f", order: 1 },
    }),
    db.category.create({
      data: { slug: "acces", label: "Contrôle d'accès", icon: "🔓", color: "#3f8fc0", order: 2 },
    }),
    db.category.create({
      data: { slug: "auth", label: "Authentification", icon: "🔑", color: "#c0a23f", order: 3 },
    }),
  ]);

  // ---------------------------------------------------------------------
  // CRYPTOGRAPHIE
  // ---------------------------------------------------------------------
  const cryptoChallenges: ChallengeSeed[] = [
    {
      slug: "cipher-caesar",
      title: "Le Chiffre de César",
      attackType: "Cryptographie classique — chiffrement par décalage",
      difficulty: "FACILE",
      points: 50,
      tagline: "Un garde paresseux a chiffré son mot de passe avec le plus vieux tour du grimoire.",
      summary:
        "Le chiffrement de César décale chaque lettre d'un même nombre de positions dans l'alphabet. " +
        "Il n'y a que 25 décalages possibles (26 moins l'identité) : cassable en une fraction de seconde, " +
        "à la main ou par force brute, sans jamais connaître la clé.",
      subtypes:
        "- **ROT13** : cas particulier avec décalage 13 (son propre inverse).\n" +
        "- **César généralisé** : décalage quelconque entre 1 et 25.\n" +
        "- **César affine** : ajoute une multiplication (`a*x+b mod 26`), toujours cassable par force brute sur `a` et `b`.",
      body:
        "Voici un message intercepté, chiffré par décalage (le décalage exact n'est pas donné) :\n\n" +
        "```\nYETZ{ex_vabyykx_wx_vxltk_gx_ikhmxcx_kbxg}\n```\n\n" +
        "Il n'y a que 26 décalages possibles. Teste-les tous (à la main, ou avec un petit script `for shift in range(26)`), " +
        "ou utilise un outil en ligne de décryptage César automatique : un seul décalage produira un texte lisible en français, " +
        "au format `FLAG{...}`.",
      defense:
        "Le chiffrement de César (et plus généralement tout chiffrement mono-alphabétique) n'offre **aucune** sécurité " +
        "face à un attaquant moderne : l'espace de clés est ridicule (25 possibilités) et l'analyse fréquentielle casse " +
        "même les variantes à clé plus large. Pour une confidentialité réelle, utilise un chiffrement symétrique moderne " +
        "authentifié (AES-GCM, ChaCha20-Poly1305) avec une clé aléatoire d'au moins 128 bits, jamais un algorithme " +
        "« fait maison » ou historique.",
      hint: "Décalage secret : 19. (YETZ → décale chaque lettre de -19, soit +7, pour revenir au texte clair.)",
      flag: "FLAG{le_chiffre_de_cesar_ne_proteje_rien}",
      order: 0,
    },
    {
      slug: "hash-md5",
      title: "Le Sceau de Boue",
      attackType: "Hachage faible — MD5 non salé, attaque par dictionnaire",
      difficulty: "FACILE",
      points: 50,
      tagline: "Un mot de passe faible, haché en MD5 sans sel : une wordlist suffit.",
      summary:
        "MD5 est un algorithme de hachage rapide et aujourd'hui considéré comme cryptographiquement cassé " +
        "(collisions pratiques connues). Même sans exploiter de collision, sa vitesse de calcul extrême " +
        "en fait un très mauvais choix pour hacher des mots de passe : des milliards de tentatives par seconde " +
        "sont possibles sur du matériel grand public (GPU), surtout sans sel.",
      subtypes:
        "- **Attaque par dictionnaire** : on hache une liste de mots de passe courants et on compare.\n" +
        "- **Rainbow tables** : tables précalculées de hash → mot de passe, inutiles si un sel aléatoire est utilisé.\n" +
        "- **Absence de sel** : deux comptes avec le même mot de passe ont le même hash MD5, ce qui le rend visible.",
      body:
        "Le hash MD5 d'un mot de passe est publié par l'API du challenge (`GET /api/jouer/hash-md5`). " +
        "Essaie des mots de passe courants (des mots liés à la taverne, par exemple) en les hachant toi-même " +
        "en MD5 et en comparant au hash publié, ou utilise directement le formulaire de vérification qui fait " +
        "ce calcul côté serveur pour toi.",
      defense:
        "Ne jamais utiliser MD5 (ni SHA-1, ni un simple SHA-256 non itéré) pour stocker des mots de passe. " +
        "Utilise une fonction de hachage de mot de passe dédiée, lente et salée par conception : " +
        "**bcrypt**, **scrypt** ou **Argon2id**, avec un coût de calcul réglé pour rester lent même sur du matériel récent.",
      hint: "Le mot cherché ressemble à un pseudonyme de joueur suivi d'un petit nombre, par exemple « motdepasse77 ». Essaie « fantome77 ».",
      flag: "FLAG{md5_sans_sel_tombe_a_la_wordlist}",
      playPath: "/jouer/hash-md5",
      order: 1,
    },
    {
      slug: "rsa-factorable",
      title: "Le Coffre à Deux Clés",
      attackType: "RSA — module factorisable",
      difficulty: "FACILE",
      points: 50,
      tagline: "Un alchimiste a choisi des nombres premiers bien trop petits pour sa clé RSA.",
      summary:
        "RSA repose sur la difficulté de factoriser un grand nombre `n = p × q`, produit de deux nombres premiers. " +
        "Si `p` et `q` sont trop petits (ici 32 bits chacun, donc `n` d'environ 64 bits), un ordinateur personnel " +
        "les retrouve en quelques secondes par simple essai de division, ce qui permet de reconstruire la clé privée " +
        "complète et de déchiffrer n'importe quel message.",
      subtypes:
        "- **Factorisation triviale** (ce challenge) : `n` tient dans un entier 64 bits, essai de division directe.\n" +
        "- **Pollard's p-1 / rho** : factorisation plus rapide quand un facteur a une structure particulière.\n" +
        "- **Fermat factorization** : efficace quand `p` et `q` sont proches l'un de l'autre.",
      body:
        "Clé publique RSA interceptée :\n\n" +
        "```\nn = 13321946737788908851\ne = 65537\n```\n\n" +
        "Chiffré intercepté (le texte clair est un simple entier) :\n\n" +
        "```\nc = 1719840563534173379\n```\n\n" +
        "`n` ne fait qu'environ 64 bits : factorise-le (essai de division, ou `factor` sous Linux, ou un script Python avec " +
        "`sympy.factorint`). Une fois `p` et `q` connus, calcule `φ(n) = (p-1)(q-1)`, puis `d = e⁻¹ mod φ(n)` " +
        "(inverse modulaire, par exemple avec l'algorithme d'Euclide étendu ou `pow(e, -1, phi)` en Python ≥ 3.8), " +
        "et enfin `m = c^d mod n`. Le résultat est un nombre entier : soumets-le comme `FLAG{ce_nombre}`.",
      defense:
        "La sécurité de RSA dépend entièrement de la taille du module `n` : les recommandations actuelles exigent " +
        "au minimum 2048 bits (idéalement 3072 ou 4096 bits) pour une clé destinée à durer plusieurs années. " +
        "Un module de 64 ou même 512 bits se factorise aujourd'hui en quelques secondes à quelques heures sur du matériel ordinaire.",
      hint: "Indice de factorisation : p = 3569570281, q = 3732086971 (vérifie que p × q = n).",
      flag: "FLAG{913024017}",
      order: 2,
    },
    {
      slug: "cipher-vigenere",
      title: "Le Chiffre de Vigenère",
      attackType: "Cryptographie classique — chiffrement polyalphabétique",
      difficulty: "NORMAL",
      points: 100,
      tagline: "Une alchimiste a utilisé un mot-clé répété pour brouiller son parchemin.",
      summary:
        "Le chiffre de Vigenère décale chaque lettre du texte clair par une lettre d'une clé répétée en boucle, " +
        "contrairement à César où le décalage est toujours le même. Historiquement surnommé « le chiffre indéchiffrable », " +
        "il tombe en réalité à l'analyse fréquentielle une fois la longueur de la clé déduite (test de Kasiski ou indice de " +
        "coïncidence), puis à une analyse fréquentielle par colonne, comme pour 6 chiffres de César indépendants.",
      subtypes:
        "- **Clé plus courte que le message** (ce challenge) : cassable par analyse de fréquence par colonne.\n" +
        "- **Clé de la même longueur que le message, aléatoire** : devient un chiffre de Vernam (masque jetable), incassable.\n" +
        "- **Variantes Beaufort / autoclave** : règles de combinaison différentes, mêmes failles structurelles.",
      body:
        "Message chiffré intercepté (lettres uniquement affectées, le reste — `{`, `}`, `_` — reste inchangé) :\n\n" +
        "```\nUZTO{gncg_ei_qyt_zx_dwttbxzs_gdaum_o_yp_tkmehtbvm}\n```\n\n" +
        "La structure `XXXX{...}` suggère fortement que le texte clair commence par `FLAG{` — c'est un **crib** " +
        "(texte clair connu) qui te donne directement les 5 premières lettres de la clé répétée : " +
        "compare `UZTO{` à `FLAG{` lettre à lettre pour en déduire le début de la clé, puis vérifie qu'elle se répète " +
        "proprement sur tout le message (longueur de clé à trouver). Un outil comme CyberChef (« Vigenère Decode » " +
        "avec recherche de clé, ou « Vigenère Brute Force ») accélère grandement la tâche.",
      defense:
        "Comme pour César, l'existence d'une clé répétée courte introduit une périodicité détectable statistiquement : " +
        "dès que la longueur de clé est devinée, chaque position redevient un simple décalage de César analysable " +
        "indépendamment. La seule variante théoriquement sûre (le masque jetable / one-time pad) exige une clé aussi " +
        "longue que le message, parfaitement aléatoire, et utilisée une seule fois — ce qui la rend impraticable pour " +
        "un usage courant. En pratique, utilise toujours un chiffrement symétrique moderne authentifié (AES-GCM, ChaCha20-Poly1305).",
      hint: "La clé est un mot en lien avec le thème du jeu, de 6 lettres : « POTION ».",
      flag: "FLAG{sans_la_cle_le_vigenere_tombe_a_la_frequence}",
      order: 3,
    },
    {
      slug: "hash-trunc",
      title: "Le Sceau Tronqué",
      attackType: "Hachage — preuve de possession par hash tronqué (16 bits)",
      difficulty: "NORMAL",
      points: 100,
      tagline: "Un garde ne publie que les 4 premiers caractères du SHA-256 d'un jeton secret.",
      summary:
        "Pour prouver la possession d'un secret sans le révéler, publier un hash cryptographique complet reste sûr " +
        "(l'inversion est infaisable). Mais publier un **hash tronqué** change radicalement la donne : avec seulement " +
        "16 bits publiés (4 caractères hexadécimaux), il n'existe que 65536 valeurs possibles — une collision se trouve " +
        "en quelques dizaines de milliers d'essais, largement à la portée d'un simple script.",
      subtypes:
        "- **Troncature de hash** (ce challenge) : réduit drastiquement l'espace de recherche.\n" +
        "- **Birthday attack** : trouver *n'importe quelle* collision est encore plus rapide que trouver une préimage précise " +
        "(racine carrée de l'espace au lieu de l'espace entier).\n" +
        "- **HMAC tronqué** : même en gardant un HMAC complet côté serveur, ne jamais exposer une version tronquée comme « preuve ».",
      body:
        "`GET /api/jouer/hash-trunc` renvoie les 4 premiers caractères hexadécimaux (16 bits) du SHA-256 d'un jeton secret. " +
        "`POST /api/jouer/hash-trunc/verify` avec `{ \"candidate\": \"...\" }` renvoie le flag si `SHA-256(candidate)` " +
        "commence par ce même préfixe — **pas besoin de retrouver le jeton secret exact**, n'importe quelle chaîne dont le " +
        "hash partage ce préfixe de 16 bits suffit. Écris un script qui génère des chaînes aléatoires (ou incrémentales), " +
        "calcule leur SHA-256 localement, et n'envoie à l'API que celle qui correspond déjà — ne fais pas des dizaines de " +
        "milliers de requêtes HTTP une par une.",
      defense:
        "Ne jamais tronquer un hash cryptographique pour l'utiliser comme preuve de possession ou de connaissance d'un " +
        "secret : la sécurité d'un hash de `n` bits dépend de ses `n` bits complets. Si une preuve plus courte est " +
        "nécessaire pour des raisons d'affichage, utilise un protocole prévu pour cela (preuve à divulgation nulle de " +
        "connaissance) plutôt qu'une simple troncature.",
      hint: "Automatise avec SHA-256 en JavaScript (`crypto.createHash` côté Node, ou `crypto.subtle.digest` côté navigateur) ou en Python (`hashlib.sha256`), dans une boucle qui teste des chaînes jusqu'à trouver le bon préfixe de 4 caractères.",
      flag: "FLAG{16_bits_ne_sont_jamais_une_preuve_valable}",
      playPath: "/jouer/hash-trunc",
      order: 4,
    },
    {
      slug: "rsa-cuberoot",
      title: "La Racine Cubique Interdite",
      attackType: "RSA — petit exposant public (e=3), absence de padding",
      difficulty: "NORMAL",
      points: 100,
      tagline: "Un e trop petit, un message trop court, aucun padding : la racine cubique suffit.",
      summary:
        "RSA chiffre `c = m^e mod n`. Si l'exposant public `e` est petit (ici 3) ET que le message `m` est assez court " +
        "pour que `m^e` reste **strictement inférieur** à `n` (pas de « wrap-around » modulaire), alors `c` est en réalité " +
        "exactement `m^3` — le modulo n'intervient jamais. Il suffit de calculer la racine cubique entière de `c` pour " +
        "retrouver `m` directement, sans jamais avoir besoin de la clé privée.",
      subtypes:
        "- **Pas de wrap-around** (ce challenge) : `m^e < n`, racine e-ième entière directe.\n" +
        "- **Håstad's broadcast attack** : le même message chiffré avec le même petit `e` pour plusieurs destinataires " +
        "différents se retrouve par théorème des restes chinois, même si chaque `m^e` individuellement dépasse `n`.\n" +
        "- **Padding manquant (PKCS#1 v1.5 / OAEP)** : un vrai padding aléatoire empêcherait `m^e < n` et cette attaque.",
      body:
        "Clé publique et chiffré interceptés :\n\n" +
        "```\nn = 1894974191172816925703927581693912401705004095936899112997271088514140571232699967816042665111816650575235247907784262301849923523962398650314607501760290419879915664188464740096960940056200266277574138703253695917933057229960593925060866454194104734963180090231816368760584418151909080257502791065574359684321820974450494670970115327182754562941531683022133377385867287074743529023412345543894044530065201399025148650429928760325438221749430269252798953168459523\ne = 3\nc = 1266664583881425607820850512597659639297835077413163018787328314411169503447707721901884307418934252844708500568803221601586705404207832359073997706049662173552408850574820112422791741703199272777791161383124236440360956183952147160008800079012031173213220283435988909412172254414887672856030154119620969132245433163102083488028552954878555326821\n```\n\n" +
        "`n` est bien trop grand pour être factorisé, mais ce n'est pas nécessaire ici : calcule la racine cubique entière " +
        "de `c` (en Python : une recherche binaire sur des entiers arbitraires, ou `from sympy import integer_nthroot; " +
        "m, exact = integer_nthroot(c, 3)`), puis convertis l'entier `m` obtenu en octets " +
        "(`m.to_bytes((m.bit_length()+7)//8, 'big')`) et décode en UTF-8 : c'est directement le flag.",
      defense:
        "Ne jamais utiliser RSA « manuel » sans schéma de padding (OAEP pour le chiffrement, PSS pour la signature) : " +
        "le padding ajoute un bourrage aléatoire qui garantit `m^e ≥ n` et empêche ce genre de récupération directe. " +
        "Préfère un exposant public standard (65537) plutôt qu'un petit exposant comme 3, par défense en profondeur, " +
        "même si le vrai problème ici est l'absence de padding.",
      hint: "Le message en clair est court : c'est directement le texte du flag, converti en un grand entier. `m^3` reste inférieur à `n` — la racine cubique entière de c donne m directement.",
      flag: "FLAG{cub3_r00t_4tt4ck_wh3n_m3ss4g3_1s_t00_sh0rt}",
      order: 5,
    },
    {
      slug: "cipher-xor",
      title: "Le Chiffre XOR Empilé",
      attackType: "Cryptographie — XOR à clé répétée, encodages empilés",
      difficulty: "DIFFICILE",
      points: 150,
      tagline: "XOR à clé répétée, puis hex, puis base64 : trois couches à retirer dans le bon ordre.",
      summary:
        "Le OU-exclusif (XOR) bit à bit avec une clé répétée en boucle est l'ancêtre direct du chiffre de Vigenère, " +
        "appliqué cette fois sur des octets bruts plutôt que sur des lettres. Il est vulnérable à exactement la même " +
        "faiblesse : si on connaît (ou devine) un fragment de texte clair (un **crib**), XOR-er ce fragment avec le " +
        "chiffré au même endroit révèle directement les octets de la clé à cette position.",
      subtypes:
        "- **Known-plaintext / crib dragging** (ce challenge) : utiliser `FLAG{` comme texte clair connu pour retrouver " +
        "la clé.\n" +
        "- **Clé courte réutilisée** : comme ici, la clé est bien plus courte que le message et se répète — c'est " +
        "justement ce qui permet l'attaque.\n" +
        "- **Encodages empilés** (hex, puis base64) : ne sont **pas** du chiffrement, juste des représentations de " +
        "texte — à retirer dans l'ordre inverse de leur ajout avant même de s'attaquer au XOR.",
      body:
        "Donnée interceptée (encodages empilés à retirer un par un) :\n\n" +
        "```\nMTIwZDE3MDIyOTM2MmEyNjFlMjQyMDMxM2IzNTMxMzMzMzFhMjQyNzI0MGIyZDMzMWEzMTNjMmMzNjFlMzAyOTMzMjkxYTM3MmUzODJiMjczMw==\n```\n\n" +
        "Étape 1 — décode le **base64** (tu obtiens une chaîne de caractères hexadécimaux).\n" +
        "Étape 2 — décode cet **hexadécimal** en octets bruts (le résultat du XOR, non lisible directement).\n" +
        "Étape 3 — ces octets sont le résultat d'un XOR à clé répétée appliqué sur un texte clair commençant très " +
        "probablement par `FLAG{`. XOR-e les 5 premiers octets obtenus à l'étape 2 avec les 5 octets ASCII de `FLAG{` " +
        "pour récupérer le début de la clé répétée, vérifie qu'elle se répète proprement, puis XOR-e l'intégralité des " +
        "octets avec la clé complète reconstituée pour obtenir le texte clair final.",
      defense:
        "XOR à clé répétée n'est jamais un chiffrement sûr, quelle que soit la longueur apparente de la clé : dès qu'un " +
        "attaquant connaît ou devine un fragment de texte clair (en-tête de fichier, mot probable, format attendu comme " +
        "`FLAG{`), il retrouve immédiatement la clé à cette position et peut l'étendre à tout le message si elle se " +
        "répète. Empiler des encodages (hex, base64) n'ajoute aucune sécurité : ce sont de simples représentations " +
        "réversibles sans aucune clé, à ne jamais confondre avec du chiffrement. Utilise un chiffrement symétrique " +
        "authentifié moderne avec une clé aléatoire de taille suffisante.",
      hint: "La clé répétée fait 7 caractères : « TAVERNE ». L'ordre des couches à retirer est : base64 → hexadécimal → XOR.",
      flag: "FLAG{xor_recupere_via_le_crib_flag_connu}",
      order: 6,
    },
    {
      slug: "hash-ext",
      title: "Le Parchemin Allongé",
      attackType: "Hachage — attaque par extension de longueur (SHA-256 sans HMAC)",
      difficulty: "DIFFICILE",
      points: 150,
      tagline: "MAC = SHA256(secret || message), sans HMAC : une faille classique de Merkle–Damgård.",
      summary:
        "SHA-256 (comme MD5 et SHA-1) repose sur une construction de Merkle–Damgård : le hash final est l'état interne " +
        "complet après avoir traité le message bourré (padding). Construire un « MAC fait maison » en calculant simplement " +
        "`SHA256(secret || message)` est dangereux : connaissant UN couple (message, mac) valide et la **longueur** du " +
        "secret (mais pas sa valeur), on peut reprendre le hash final comme nouvel état interne et continuer le calcul " +
        "pour obtenir le mac d'un message **étendu** (`message || bourrage_MD || extension`), sans jamais connaître le secret.",
      subtypes:
        "- **Length extension classique** (ce challenge) : sur SHA-256, MD5 ou SHA-1, construction Merkle–Damgård.\n" +
        "- **HMAC** : construction `H(K ⊕ opad || H(K ⊕ ipad || message))` qui résiste précisément à cette attaque " +
        "(c'est pour cela qu'il faut toujours utiliser HMAC plutôt qu'un hash simple pour un MAC).\n" +
        "- **SHA-3 / BLAKE2** : constructions « sponge » non vulnérables à l'extension de longueur, même sans HMAC.",
      body:
        "`GET /api/jouer/hash-ext` renvoie un couple légitime `(message, mac)` ainsi que la **longueur en octets** du " +
        "secret utilisé — jamais le secret lui-même. Le message original est `role=guest`. Utilise un outil dédié " +
        "(`hashpump` en C, ou `hlextend` en Python : `pip install hlextend`) qui calcule pour toi le bourrage MD exact " +
        "et le nouveau mac, à partir de : l'algorithme (`sha256`), le message original, le mac original, la longueur du " +
        "secret, et la donnée à ajouter (`;role=admin` ou `&role=admin` par exemple — le format exact de séparation " +
        "n'a pas besoin d'être deviné, le contrôle côté serveur cherche juste la sous-chaîne `role=admin` n'importe où " +
        "dans le message étendu). L'outil te donne un nouveau message (en hexadécimal) et un nouveau mac : envoie-les " +
        "à `POST /api/jouer/hash-ext/verify` avec `{ \"messageHex\": \"...\", \"mac\": \"...\" }`.",
      defense:
        "Ne jamais construire un MAC comme `H(secret || message)` avec un hash de type Merkle–Damgård (MD5, SHA-1, " +
        "SHA-256, SHA-512) : c'est systématiquement vulnérable à l'extension de longueur. Utilise toujours **HMAC** " +
        "(`HMAC-SHA256`, etc.), dont la double application du hash neutralise précisément cette attaque, ou un hash de " +
        "construction « sponge » comme SHA-3/BLAKE2/BLAKE3 qui n'y est pas sujet même en mode `H(secret||message)`.",
      hint: "La longueur du secret (en octets) est donnée par l'oracle — c'est l'information clé pour que l'outil de length-extension calcule le bon bourrage MD. Cherche « hlextend » (Python) ou « hashpump » (CLI) pour automatiser le calcul.",
      flag: "FLAG{sha256_sans_hmac_s_etend_comme_un_parchemin}",
      playPath: "/jouer/hash-ext",
      order: 7,
    },
    {
      slug: "rsa-common-modulus",
      title: "Les Modules Jumeaux",
      attackType: "RSA — facteur premier partagé entre deux clés (attaque GCD)",
      difficulty: "DIFFICILE",
      points: 150,
      tagline: "Un générateur de nombres premiers paresseux a réutilisé le même facteur dans deux clés.",
      summary:
        "Si deux modules RSA distincts `n1 = p×q1` et `n2 = p×q2` partagent un même facteur premier `p` (par exemple " +
        "parce qu'un générateur de nombres aléatoires de mauvaise qualité, ou un système embarqué peu entropique, a " +
        "régénéré la même « graine » de premier), alors `p` se retrouve instantanément en calculant simplement " +
        "`gcd(n1, n2)` — sans effort de factorisation. Une fois `p` connu, `q1 = n1 / p`, et la clé privée complète " +
        "associée à `n1` se reconstruit normalement.",
      subtypes:
        "- **Facteur partagé entre deux clés** (ce challenge) : `gcd(n1, n2) ≠ 1` révèle immédiatement un facteur commun.\n" +
        "- **Générateurs de nombres aléatoires faibles** : cause réelle documentée (ex. CVE historiques sur des " +
        "équipements réseau embarqués générant des clés RSA avec une entropie insuffisante au démarrage).\n" +
        "- **Attaque du module commun (« common modulus »)** : variante différente où c'est le **même** `n` qui est " +
        "réutilisé avec deux exposants publics différents pour le même message — à ne pas confondre avec celle-ci.",
      body:
        "Deux clés publiques RSA interceptées, provenant de deux services différents mais générées par le même " +
        "équipement défaillant :\n\n" +
        "```\nn1 = 1027845704386390206478752428127072510140560947348403853625142052051488340499356268675749951717022565130473230007506250596213308411681816765387267466171708612889239931432251439271840975903587658614427905458068688389863999269686771959\nn2 = 1148237941279232325744680017548451567468460547300989856312239569655829594342820689545729390490850265340139368852494922580183725453970924179812570230760761397081080126962859939064781151064018232441511044526240584980207963251084285067\ne = 65537\nc1 = 647837849630899131109712904960311361212427382367638765643437244130825302117148239369929254434778000211303325382757644966222266313622477530786654302645386900438670746205242558641187177493985194938369585439942772295938763998555261817\n```\n\n" +
        "(`c1` est le chiffré du message avec `n1`). Calcule `p = gcd(n1, n2)` (en Python : `from math import gcd`, ou " +
        "`sympy.gcd`), puis `q1 = n1 // p`, `φ(n1) = (p-1)*(q1-1)`, `d1 = pow(e, -1, φ(n1))`, et enfin " +
        "`m = pow(c1, d1, n1)`. Convertis l'entier `m` en octets puis en UTF-8 pour lire le flag.",
      defense:
        "Chaque clé RSA doit être générée avec des nombres premiers **indépendants et imprévisibles**, issus d'un " +
        "générateur de nombres aléatoires cryptographiquement sûr disposant de suffisamment d'entropie. Un système " +
        "qui génère des clés juste après son démarrage, avant d'avoir accumulé assez d'entropie matérielle, est un " +
        "terrain propice à ce type de collision. Auditer régulièrement un parc de clés publiques avec des outils comme " +
        "`batch GCD` permet de détecter ce genre de réutilisation à grande échelle (c'est ainsi que des recherches " +
        "académiques ont découvert des milliers de clés RSA vulnérables sur Internet en pratique).",
      hint: "gcd(n1, n2) n'est pas égal à 1 : c'est exactement le facteur premier partagé p. Python : from math import gcd.",
      flag: "FLAG{g3n3r4t3ur_f41bl3_m3m3_pr3m13r_p4rt4g3}",
      order: 8,
    },
  ];

  // ---------------------------------------------------------------------
  // INJECTIONS
  // ---------------------------------------------------------------------
  const injectionChallenges: ChallengeSeed[] = [
    {
      slug: "sqli",
      title: "L'Échoppe Bavarde",
      attackType: "Injection SQL — in-band (UNION-based)",
      difficulty: "NORMAL",
      points: 100,
      tagline: "Un moteur de recherche d'articles qui affiche les erreurs SQL telles quelles.",
      summary:
        "L'injection SQL survient quand une entrée utilisateur est concaténée directement dans une requête SQL au " +
        "lieu d'être passée en paramètre. Ici, le terme de recherche est inséré brut dans une clause `ILIKE`, ce qui " +
        "permet de sortir de la chaîne de caractères prévue et d'ajouter sa propre logique SQL — y compris un " +
        "`UNION SELECT` qui fusionne les résultats d'une table complètement différente dans la réponse.",
      subtypes:
        "- **In-band / UNION-based** (ce challenge) : le résultat de l'injection est visible directement dans la réponse.\n" +
        "- **Error-based** : les messages d'erreur SQL eux-mêmes (affichés ici sans filtrage) peuvent fuiter de " +
        "l'information, même sans UNION.\n" +
        "- **Blind boolean / blind time** : voir « Le Forgeron Silencieux » et « Le Sablier de l'Alchimiste ».",
      body:
        "La recherche interroge : `SELECT id, name, price, description FROM \"ShopProduct\" WHERE name ILIKE '%<q>%'`. " +
        "La table `ShopProduct` a 4 colonnes (id entier, name texte, price entier, description texte). Une autre table, " +
        "`ShopSecret`, contient le flag mais n'est jamais affichée normalement. Essaie de fermer la chaîne `%...%` et " +
        "d'ajouter un `UNION SELECT` avec exactement 4 colonnes de types compatibles, en piochant dans `ShopSecret` " +
        "(colonnes : id entier, label texte, value texte — complète avec une valeur entière littérale pour aligner les " +
        "types). Par exemple, en recherche : `' UNION SELECT 1, label, 0, value FROM \"ShopSecret\" -- `",
      defense:
        "Ne jamais construire une requête SQL par concaténation de chaînes avec une entrée utilisateur. Utilise " +
        "systématiquement des **requêtes paramétrées / préparées** (placeholders `$1`, `?`, ou l'API de ton ORM qui " +
        "échappe automatiquement), ce qui empêche toute entrée utilisateur d'être interprétée comme du SQL, quel que " +
        "soit son contenu. Applique aussi le principe de moindre privilège : le compte de base de données de " +
        "l'application ne devrait avoir accès qu'aux tables dont elle a réellement besoin.",
      hint: "Le nom de la table secrète est \"ShopSecret\" (avec guillemets doubles, Postgres est sensible à la casse pour les noms créés avec majuscules). Elle a 3 colonnes : id, label, value.",
      flag: "FLAG{union_select_devoile_le_secret_de_lechoppe}",
      playPath: "/jouer/sqli",
      order: 0,
    },
    {
      slug: "sqli-blind-bool",
      title: "Le Forgeron Silencieux",
      attackType: "Injection SQL — blind booléenne",
      difficulty: "NORMAL",
      points: 100,
      tagline: "Ni erreur, ni contenu affiché : seulement « Disponible » ou « Indisponible ».",
      summary:
        "Dans une injection SQL « blind » (à l'aveugle), l'application ne renvoie ni message d'erreur ni contenu " +
        "exploitable directement — seulement une variation binaire de comportement (ici : « Disponible » / " +
        "« Indisponible »). On exploite cette seule différence en injectant des conditions booléennes dont la " +
        "véracité fait basculer la réponse, ce qui permet d'extraire des données bit par bit ou caractère par caractère.",
      subtypes:
        "- **Boolean-based blind** (ce challenge) : la réponse varie selon qu'une condition injectée est vraie ou fausse.\n" +
        "- **Content-based blind** : variante où c'est la présence/absence d'un élément dans une liste qui sert d'oracle.\n" +
        "- **Time-based blind** : voir « Le Sablier de l'Alchimiste » — utilisée quand même la différence booléenne " +
        "n'est pas observable.",
      body:
        "La requête est : `SELECT COUNT(*) FROM \"BlindSku\" WHERE sku = '<sku>' AND available = true`. Tu ne vois " +
        "jamais le contenu de la table, seulement si le compte est > 0 (« Disponible ») ou non. Ferme la chaîne du " +
        "paramètre `sku` et injecte ta propre condition, par exemple pour tester le premier caractère du champ secret : " +
        "`' OR (SELECT substring(\"secretNote\",1,1) FROM \"BlindSku\" WHERE \"secretNote\" IS NOT NULL) = 'F' -- `. " +
        "Fais varier le caractère testé et sa position pour reconstruire le flag entier, caractère par caractère " +
        "(automatise avec un script plutôt qu'à la main).",
      defense:
        "Les injections aveugles démontrent qu'il ne suffit pas de masquer les messages d'erreur ou le contenu brut " +
        "pour se protéger : la seule vraie défense reste les requêtes paramétrées. Limiter le débit de requêtes " +
        "(rate-limiting) peut ralentir une extraction aveugle mais ne corrige pas la vulnérabilité sous-jacente.",
      hint: "Les noms de colonnes en camelCase créés par Prisma (comme secretNote) doivent être entre guillemets doubles dans le SQL brut Postgres : \"secretNote\".",
      flag: "FLAG{oracle_booleen_extrait_bit_par_bit}",
      playPath: "/jouer/sqli-blind-bool",
      order: 1,
    },
    {
      slug: "sqli-blind-time",
      title: "Le Sablier de l'Alchimiste",
      attackType: "Injection SQL — blind temporelle",
      difficulty: "DIFFICILE",
      points: 150,
      tagline: "La réponse est toujours identique : seul le délai peut trahir une information.",
      summary:
        "Quand même la réponse booléenne n'est observable d'aucune façon (réponse strictement identique dans tous " +
        "les cas), il reste un canal : le **temps** de réponse. En injectant une fonction de pause conditionnelle " +
        "(`pg_sleep(n)`) qui ne s'exécute que si une condition est vraie, un délai de réponse anormalement long " +
        "révèle que la condition injectée était vérifiée — sans aucune autre différence observable.",
      subtypes:
        "- **Time-based blind** (ce challenge) : `pg_sleep()` conditionnel comme unique canal d'information.\n" +
        "- **Boolean-based blind** : voir « Le Forgeron Silencieux » — plus rapide à exploiter quand disponible.\n" +
        "- **Heavy query blind** : variante où, au lieu de `pg_sleep()`, une requête volontairement coûteuse en " +
        "calcul (jointure cartésienne, fonction récursive) sert le même rôle de délai conditionnel.",
      body:
        "La requête est : `SELECT id FROM \"CouponCode\" WHERE code = '<code>'` — la réponse HTTP est **toujours** " +
        "`{\"message\": \"Code vérifié. Merci de votre patience.\"}`, quel que soit le résultat réel. Ferme la " +
        "chaîne du paramètre `code` et injecte une pause conditionnelle, par exemple pour tester le premier " +
        "caractère du champ secret : `' OR (SELECT CASE WHEN substring(\"secretNote\",1,1)='F' THEN pg_sleep(2) " +
        "ELSE pg_sleep(0) END FROM \"CouponCode\" WHERE \"isSecret\"=true) IS NOT NULL -- `. Mesure le temps de " +
        "réponse (le formulaire l'affiche) : un délai de ~2 secondes confirme le caractère testé, automatise la " +
        "recherche caractère par caractère.",
      defense:
        "Les injections temporelles aveugles démontrent qu'un canal auxiliaire (ici, le temps) peut fuiter de " +
        "l'information même quand la réponse applicative elle-même est parfaitement uniforme. La seule vraie " +
        "défense reste les requêtes paramétrées, qui empêchent toute interprétation de l'entrée comme du SQL — " +
        "aucune réponse uniforme ni limitation de débit ne corrige la vulnérabilité sous-jacente, elles ne font que " +
        "ralentir son exploitation.",
      hint: "Les colonnes camelCase (secretNote, isSecret) doivent être entre guillemets doubles en SQL brut Postgres. Mesure le délai : ~2s de différence confirme ta condition.",
      flag: "FLAG{pg_sleep_trahit_le_silence_du_sablier}",
      playPath: "/jouer/sqli-blind-time",
      order: 2,
    },
    {
      slug: "sqli-nosql",
      title: "Le Grimoire Sans Loi",
      attackType: "Injection NoSQL — opérateurs de requête non filtrés",
      difficulty: "NORMAL",
      points: 100,
      tagline: "Une API JSON qui accepte un objet d'opérateurs à la place d'un simple mot de passe.",
      summary:
        "Les bases « document » (type MongoDB) acceptent des objets d'opérateurs de requête (`$ne`, `$gt`, `$regex`...) " +
        "à la place de valeurs littérales. Si une API ne vérifie jamais que le champ reçu est bien une chaîne de " +
        "caractères simple avant de l'utiliser dans une comparaison, un attaquant peut envoyer un objet JSON " +
        "d'opérateur à la place d'un mot de passe pour contourner entièrement l'authentification.",
      subtypes:
        "- **Opérateur `$ne` (not-equal)** (ce challenge) : `{\"password\": {\"$ne\": null}}` est presque toujours vrai.\n" +
        "- **Opérateur `$gt` / `$regex`** : permettent respectivement une comparaison d'ordre ou un motif, utile pour " +
        "extraire un mot de passe caractère par caractère même sans connaître `$ne`.\n" +
        "- **JavaScript injection (`$where`)** : sur une vraie installation MongoDB, certains opérateurs permettent " +
        "d'exécuter du code JavaScript arbitraire côté serveur — un risque bien plus grave encore.",
      body:
        "`POST /api/jouer/sqli-nosql/login` avec `{ \"username\": \"admin\", \"password\": <valeur> }`. Le champ " +
        "`password` n'est jamais vérifié comme devant être une chaîne : envoie un objet à la place, par exemple " +
        "`{\"$ne\": null}` (toujours vrai sauf si le mot de passe réel est littéralement `null`) ou `{\"$ne\": \"\"}`. " +
        "Le formulaire du challenge accepte du JSON brut dans le champ mot de passe pour cet usage.",
      defense:
        "Valide systématiquement le **type** de chaque champ reçu avant de l'utiliser dans une requête, surtout face " +
        "à une entrée JSON où un attaquant contrôle entièrement la structure des données (objet au lieu de chaîne). " +
        "Avec un vrai moteur MongoDB, utilise en complément les opérateurs d'échappement fournis par le driver officiel " +
        "et envisage le mode `strict` qui refuse les clés commençant par `$` dans les entrées utilisateur.",
      hint: "Essaie {\"$ne\": null} comme mot de passe pour le compte admin — le champ accepte du JSON brut, pas seulement du texte.",
      flag: "FLAG{loperateur_ne_remplace_jamais_la_validation_de_type}",
      playPath: "/jouer/sqli-nosql",
      order: 3,
    },
    {
      slug: "xss-easy",
      title: "Le Tableau d'Annonces",
      attackType: "XSS réfléchie — aucun filtre",
      difficulty: "FACILE",
      points: 50,
      tagline: "Le paramètre ?msg= est réaffiché tel quel, sans aucun échappement.",
      summary:
        "Une injection de script inter-site (XSS) réfléchie survient quand une entrée reçue dans l'URL ou un " +
        "formulaire est réinjectée directement dans le HTML de la page, sans échappement. Le navigateur de la victime " +
        "exécute alors n'importe quel code JavaScript fourni par l'attaquant, dans le contexte de confiance du site visité.",
      subtypes:
        "- **Réfléchie** (ce challenge) : le payload vient directement de l'URL/requête courante, sans passer par une " +
        "base de données.\n" +
        "- **Stockée** : voir « Le Parchemin Partagé » — le payload est enregistré et affecte d'autres visiteurs plus tard.\n" +
        "- **DOM-based** : variante où c'est du JavaScript côté client (pas le serveur) qui insère l'entrée dans le DOM " +
        "de façon non sûre.",
      body:
        "Visite `/jouer/xss-easy?msg=<ton_payload>`. Le contenu de `msg` est inséré sans échappement dans la page. " +
        "Un élément caché `#secret-flag` contient le flag mais n'est jamais affiché par défaut (`display: none`) : " +
        "fais exécuter du JavaScript (par exemple `<script>document.title=document.getElementById('secret-flag')." +
        "textContent</script>`, ou un gestionnaire d'événement comme `<img src=x onerror=\"...\">`) pour lire son " +
        "contenu et l'afficher à l'écran (dans le titre de la page, dans une alerte, etc.).",
      defense:
        "Échappe systématiquement toute donnée utilisateur avant de l'insérer dans du HTML (dans React/Next.js, cela " +
        "signifie : n'utilise `dangerouslySetInnerHTML` qu'avec un contenu de confiance ou passé par une bibliothèque " +
        "de nettoyage comme DOMPurify). Ajoute une Content-Security-Policy stricte en défense en profondeur, et " +
        "n'affiche jamais de secret dans un élément simplement masqué par CSS : le contenu reste présent dans le DOM " +
        "et lisible par n'importe quel script.",
      hint: "Essaie <script>alert(document.getElementById('secret-flag').textContent)</script> dans le champ msg.",
      flag: "FLAG{xss_r3fl3ch13_z3ro_f1ltr3_f4c1l3}",
      playPath: "/jouer/xss-easy",
      order: 4,
    },
    {
      slug: "xss",
      title: "Le Parchemin Partagé",
      attackType: "XSS stockée — vol de cookie via un bot admin simulé",
      difficulty: "NORMAL",
      points: 100,
      tagline: "Un pastebin sans échappement, relu par un bot admin qui porte un cookie de session.",
      summary:
        "Une XSS stockée est encore plus dangereuse qu'une XSS réfléchie : le payload est enregistré côté serveur " +
        "(ici, dans un paste public) et s'exécute pour **chaque visiteur** qui consulte le contenu, y compris, dans ce " +
        "challenge, un bot administrateur simulé qui relit les pastes signalés en portant un cookie de session secret.",
      subtypes:
        "- **Stockée, vol de cookie** (ce challenge) : le but est de faire fuiter `document.cookie` vers un endroit où " +
        "l'attaquant peut le récupérer.\n" +
        "- **Stockée, défacement** : variante où le but est juste de modifier l'apparence/le contenu vu par les autres " +
        "visiteurs, sans vol de données.\n" +
        "- **Self-XSS** : à ne pas confondre — n'affecte que l'attaquant lui-même, sans impact réel sur d'autres utilisateurs.",
      body:
        "`POST /api/jouer/xss/paste` avec `{ \"content\": \"<ton_payload>\" }` pour publier un paste (aucun filtre). " +
        "Puis clique « 🤖 Signaler au bot admin » sur ton paste (ou `POST /api/jouer/xss/report` avec `{ \"id\": ... }`) " +
        "pour faire relire ton paste par le bot admin, qui porte un cookie secret `adm_sess_7f3a9c1e` (jamais révélé " +
        "au joueur). Un payload comme `<script>fetch('/api/jouer/xss/report?leak='+document.cookie)</script>` " +
        "exécuté par le bot ferait fuiter ce cookie — mais ici, la détection se fait simplement en vérifiant si la " +
        "valeur du cookie apparaît n'importe où dans le DOM final après exécution de ton script : essaie plutôt " +
        "d'écrire la valeur du cookie quelque part visible, par exemple `<script>document.title=document.cookie</script>`.",
      defense:
        "Toute donnée fournie par un utilisateur et affichée à d'autres doit être échappée ou nettoyée (DOMPurify côté " +
        "serveur ou client) avant insertion dans le HTML. Marque les cookies de session sensibles en `HttpOnly` pour " +
        "qu'ils soient totalement inaccessibles à JavaScript, même en cas de XSS réussie — c'est la défense la plus " +
        "robuste contre le vol de cookie spécifiquement (même si elle ne corrige pas la XSS elle-même).",
      hint: "Le bot exécute vraiment le JavaScript de ton paste. Fais-lui écrire document.cookie quelque part que la détection peut voir, par exemple dans document.title ou dans le HTML de la page.",
      flag: "FLAG{xss_cookie_stealing_works_on_the_admin_bot}",
      playPath: "/jouer/xss",
      order: 5,
    },
    {
      slug: "xss-hard",
      title: "Le Conseil Sous Scellés",
      attackType: "XSS stockée — contournement de liste noire + CSP mal configurée",
      difficulty: "DIFFICILE",
      points: 150,
      tagline: "Une liste noire filtre les motifs connus ; une CSP est présente, mais autorise `unsafe-inline`.",
      summary:
        "Deux défenses sont en place ici — une liste noire de motifs dangereux (`<script`, `onerror`, `onload`, " +
        "`javascript:`) et un en-tête Content-Security-Policy — mais aucune des deux n'est suffisante seule : la liste " +
        "noire ne couvre pas tous les gestionnaires d'événements HTML possibles, et une CSP qui autorise " +
        "`'unsafe-inline'` n'empêche absolument pas l'exécution de JavaScript inline, quel que soit le vecteur utilisé.",
      subtypes:
        "- **Contournement de liste noire** (ce challenge) : utiliser un gestionnaire d'événement moins courant, non " +
        "listé (`onfocus` avec `autofocus`, par exemple).\n" +
        "- **CSP avec `unsafe-inline`** (ce challenge) : donne une fausse impression de sécurité si elle n'interdit pas " +
        "explicitement le JavaScript inline.\n" +
        "- **Listes blanches vs listes noires** : une liste blanche de balises/attributs autorisés est presque " +
        "toujours plus sûre qu'une liste noire de motifs interdits, qui oublie toujours des cas.",
      body:
        "`POST /api/jouer/xss-hard/petition` avec `{ \"content\": \"<payload>\" }` — rejeté si le contenu (en " +
        "minuscules) contient `<script`, `onerror`, `onload` ou `javascript:`. Un gestionnaire d'événement moins " +
        "connu passe sans problème : essaie `<input autofocus onfocus=\"document.title=document.cookie\">` " +
        "(l'attribut `autofocus` déclenche automatiquement le focus, donc `onfocus` s'exécute sans interaction de " +
        "l'utilisateur). Transmets ensuite ta pétition au Conseil (bot admin, cookie secret " +
        "`council_sess_b91d4f`) via « 🏛️ Transmettre au Conseil ».",
      defense:
        "Les listes noires de motifs échouent presque toujours à long terme : la surface d'attaque XSS (gestionnaires " +
        "d'événements HTML, protocoles d'URL, encodages) est immense et évolue. Préfère une liste **blanche** stricte " +
        "de balises et d'attributs autorisés (ou un nettoyage via DOMPurify en mode « whitelist »). Et surtout, ne " +
        "jamais inclure `'unsafe-inline'` dans une Content-Security-Policy destinée à limiter les scripts : utilise " +
        "des nonces (`script-src 'nonce-...'`) ou des hash de script autorisés, générés dynamiquement côté serveur.",
      hint: "<input autofocus onfocus=\"...\"> contourne la liste noire : autofocus déclenche onfocus automatiquement, sans clic, dès que le navigateur affiche l'élément.",
      flag: "FLAG{csp_unsafe_inline_blocklist_bypassed}",
      playPath: "/jouer/xss-hard",
      order: 6,
    },
    {
      slug: "cmdi",
      title: "Le Page aux Ordres",
      attackType: "Injection de commande — concaténation shell non filtrée",
      difficulty: "NORMAL",
      points: 100,
      tagline: "Un formulaire ping qui concatène ton entrée dans une commande shell, sans aucun filtre.",
      summary:
        "Une injection de commande survient quand une entrée utilisateur est concaténée directement dans une " +
        "commande shell exécutée côté serveur (ici : `ping <entrée>`). Les métacaractères shell (`;`, `&&`, `||`, " +
        "`|`) permettent d'enchaîner d'autres commandes arbitraires après la commande prévue. " +
        "**Environnement entièrement simulé** : aucune vraie commande système n'est jamais exécutée (pas de " +
        "`child_process`, pas de shell réel) — un faux interpréteur en mémoire reproduit fidèlement le piège pédagogique " +
        "sans jamais exposer de véritable exécution de code sur l'infrastructure partagée.",
      subtypes:
        "- **Concaténation directe avec séparateurs** (ce challenge) : `;`, `&&`, `||` enchaînent des commandes " +
        "distinctes.\n" +
        "- **Substitution de commande** : `$(commande)` ou `` `commande` `` insère le résultat d'une sous-commande.\n" +
        "- **Pipe (`|`)** : redirige la sortie d'une commande vers l'entrée d'une autre, utile pour filtrer ou " +
        "transformer un résultat.",
      body:
        "Le champ « hôte » est inséré dans `ping <hôte>` sans filtrage. Essaie d'enchaîner une autre commande avec " +
        "un séparateur, par exemple : `localhost; cat /flag.txt` ou `localhost && cat /flag.txt`. L'environnement " +
        "simulé reconnaît quelques commandes de base : `ping`, `ls`, `cat`, `whoami`, `id`.",
      defense:
        "Ne jamais construire une commande shell par concaténation d'une entrée utilisateur. Si l'appel à un " +
        "programme externe est réellement nécessaire, utilise une API qui exécute le programme directement avec un " +
        "tableau d'arguments séparés (par exemple `execve`/`child_process.spawn` avec un tableau, jamais " +
        "`child_process.exec` avec une chaîne), ce qui empêche toute interprétation de métacaractères shell. Valide " +
        "aussi strictement le format attendu de l'entrée (ex. une adresse IP ou un nom d'hôte valide uniquement) par " +
        "liste blanche.",
      hint: "Sépare ta commande de celle attendue avec ; && ou ||, par exemple : localhost; cat /flag.txt",
      flag: "FLAG{commande_injectee_dans_un_faux_shell_isole}",
      playPath: "/jouer/cmdi",
      order: 7,
    },
  ];

  // ---------------------------------------------------------------------
  // CONTRÔLE D'ACCÈS (IDOR, LFI, SSRF)
  // ---------------------------------------------------------------------
  const accesChallenges: ChallengeSeed[] = [
    {
      slug: "idor-easy",
      title: "Les Reçus du Marchand",
      attackType: "IDOR — absence totale d'authentification",
      difficulty: "FACILE",
      points: 50,
      tagline: "Aucune authentification n'existe : chaque reçu est consultable en changeant l'id.",
      summary:
        "IDOR (Insecure Direct Object Reference) désigne l'accès à une ressource via un identifiant direct " +
        "(souvent un simple entier séquentiel dans une URL) sans vérifier que l'utilisateur a le droit d'y accéder. " +
        "Dans sa forme la plus simple, comme ici, il n'y a même pas d'authentification du tout : n'importe qui peut " +
        "parcourir tous les identifiants.",
      subtypes:
        "- **Sans authentification** (ce challenge) : le pire des cas, aucune barrière.\n" +
        "- **Authentifié mais non autorisé** : voir « Le Coffre du Voisin » — il faut être connecté, mais rien ne " +
        "vérifie la propriété de la ressource.\n" +
        "- **Identifiants opaques (UUID)** : voir « Le Registre du Chancelier » — rend l'énumération plus difficile " +
        "mais ne remplace jamais un vrai contrôle d'autorisation si l'id fuite par ailleurs.",
      body:
        "`GET /api/jouer/idor-easy/recu/<id>` renvoie le reçu correspondant, sans aucune vérification. Les ids 1 à 5 " +
        "sont des reçus normaux. Essaie d'autres valeurs d'id (parcours séquentiel, ou essaie des nombres plus " +
        "« intéressants ») pour trouver un reçu qui contient plus qu'une simple commande.",
      defense:
        "Même en l'absence totale d'authentification sur un service, évite d'utiliser des identifiants séquentiels " +
        "prévisibles pour des ressources potentiellement sensibles : préfère des identifiants opaques (UUID v4) qui " +
        "ne peuvent pas être énumérés par simple incrémentation. Mais la vraie correction reste d'exiger une " +
        "authentification et une vérification d'autorisation pour toute ressource qui n'est pas destinée à être " +
        "publique.",
      hint: "Essaie l'id 42 — un reçu bien plus intéressant que les commandes ordinaires 1 à 5.",
      flag: "FLAG{aucune_auth_aucun_controle_aucune_limite}",
      playPath: "/jouer/idor-easy",
      order: 0,
    },
    {
      slug: "idor",
      title: "Le Coffre du Voisin",
      attackType: "IDOR — authentifié mais non autorisé",
      difficulty: "NORMAL",
      points: 100,
      tagline: "Être connecté suffit à consulter n'importe quel coffre, pas seulement le sien.",
      summary:
        "Ici, une vraie authentification existe (il faut un compte CHRONOS et être connecté), mais c'est la " +
        "**seule** vérification effectuée : l'API ne vérifie jamais que le coffre demandé appartient bien à " +
        "l'utilisateur connecté. C'est la forme la plus courante d'IDOR en conditions réelles — un contrôle " +
        "d'authentification présent, mais un contrôle d'**autorisation** (ownership) manquant.",
      subtypes:
        "- **Authentifié, autorisation manquante** (ce challenge) : la faille la plus fréquente en audit réel.\n" +
        "- **BOLA (Broken Object Level Authorization)** : nom donné à cette même classe de faille dans le contexte " +
        "des API (voir OWASP API Security Top 10, #1).\n" +
        "- **Protection incohérente entre endpoints** : voir « Le Registre du Chancelier » — même donnée, deux routes, " +
        "deux niveaux de protection différents.",
      body:
        "Connecte-toi d'abord sur CHRONOS (inscription si besoin), puis va sur `/jouer/idor` et consulte " +
        "`GET /api/jouer/idor/coffre/<id>` avec différents id — l'API vérifie seulement que tu es connecté, jamais " +
        "que le coffre t'appartient. Essaie de parcourir des id plus élevés que ceux qu'on t'aurait normalement " +
        "attribués.",
      defense:
        "Pour chaque accès à une ressource identifiée par id, vérifie systématiquement côté serveur que " +
        "`ressource.ownerId === utilisateurConnecté.id` (ou l'équivalent pour des relations plus complexes, comme " +
        "l'appartenance à une organisation). N'oublie aucune méthode HTTP : un contrôle présent sur GET mais absent " +
        "sur PATCH/DELETE sur le même endpoint reste une faille complète.",
      hint: "Les coffres « intéressants » ne sont pas dans la plage 1 à 5. Essaie un id à trois chiffres, par exemple autour de 777.",
      flag: "FLAG{connecte_ne_veut_pas_dire_autorise}",
      playPath: "/jouer/idor",
      order: 1,
    },
    {
      slug: "idor-hard",
      title: "Le Registre du Chancelier",
      attackType: "IDOR — BOLA avec identifiants opaques et protection incohérente",
      difficulty: "DIFFICILE",
      points: 150,
      tagline: "Un annuaire fuite des id opaques ; une route GET n'importe quoi, sa PATCH jumelle vérifie tout.",
      summary:
        "Ce challenge combine deux subtilités réelles : (1) les identifiants sont des chaînes opaques façon UUID, " +
        "pas de simples entiers — mais un annuaire « pratique » permet de retrouver l'id de n'importe qui à partir " +
        "de son nom affiché, ce qui annule l'avantage de l'opacité ; (2) la route `GET` de lecture d'un dossier ne " +
        "vérifie que l'authentification, tandis que la route `PATCH` de modification du **même** dossier vérifie " +
        "correctement la propriété — illustrant une protection incohérente entre deux méthodes d'un même endpoint.",
      subtypes:
        "- **Identifiants opaques contournés par fuite indirecte** (ce challenge, étape 1) : l'annuaire révèle l'id " +
        "à partir du nom.\n" +
        "- **BOLA sur GET, protection correcte sur PATCH** (ce challenge, étape 2) : incohérence classique en audit " +
        "d'API réelles.\n" +
        "- **Authentification isolée** : ce challenge utilise son propre système de jeton (JWT), séparé de la " +
        "session principale CHRONOS, pour simuler une « application dans l'application ».",
      body:
        "1. Connecte-toi avec `alice / alicepass123` (ou `bob / bobpass123`) sur `/jouer/idor-hard` pour obtenir un " +
        "jeton (JWT).\n" +
        "2. Utilise l'annuaire `GET /api/jouer/idor-hard/annuaire?nom=Chancelier` pour retrouver l'id opaque du " +
        "compte du Chancelier (recherche insensible à la casse, par sous-chaîne).\n" +
        "3. Avec ton jeton (header `Authorization: Bearer <token>`), appelle " +
        "`GET /api/jouer/idor-hard/registre/<id_du_chancelier>` — la route vérifie seulement que tu es connecté, " +
        "jamais que ce dossier t'appartient : elle te renverra le dossier du Chancelier, qui contient le flag.",
      defense:
        "Utiliser des identifiants opaques (UUID) est une bonne pratique de défense en profondeur, mais ne remplace " +
        "**jamais** un vrai contrôle d'autorisation : si l'id fuite par un autre canal (ici, un annuaire de " +
        "recherche), l'opacité ne protège plus rien. Applique le contrôle de propriété de façon strictement identique " +
        "sur **toutes** les méthodes HTTP d'un même endpoint (GET, PATCH, DELETE...) — un audit qui ne vérifie qu'une " +
        "seule méthode laisse facilement passer ce genre d'incohérence.",
      hint: "L'annuaire /api/jouer/idor-hard/annuaire?nom=... accepte une recherche partielle. Cherche « Chancelier » pour obtenir son id, puis lis son dossier avec GET (pas PATCH).",
      flag: "FLAG{bola_get_sans_verification_de_propriete}",
      playPath: "/jouer/idor-hard",
      order: 2,
    },
    {
      slug: "lfi-easy",
      title: "Le Scribe Négligent",
      attackType: "LFI — reproduction du comportement d'os.path.join (Python)",
      difficulty: "FACILE",
      points: 50,
      tagline: "Un chemin absolu fourni en entrée ignore totalement le dossier de base prévu.",
      summary:
        "L'inclusion de fichier local (LFI) permet de lire des fichiers arbitraires du serveur en manipulant un " +
        "chemin fourni en entrée. Ce challenge reproduit un piège spécifique à Python : `os.path.join(base, chemin)` " +
        "**ignore complètement** `base` si `chemin` commence par un `/` — un comportement contre-intuitif que " +
        "beaucoup de développeurs ignorent, pensant (à tort) que la concaténation de chemin les protège.",
      subtypes:
        "- **os.path.join avec chemin absolu** (ce challenge) : l'argument « base » est silencieusement ignoré.\n" +
        "- **Traversal classique (`../`)** : voir « La Bibliothèque Interdite » — fonctionne même sans ce piège " +
        "spécifique à Python.\n" +
        "- **Null byte injection (`%00`)** : technique historique (sur de vieilles versions de PHP/Python) pour " +
        "tronquer une extension de fichier imposée — non applicable ici.",
      body:
        "`GET /api/jouer/lfi-easy?filename=<nom>` résout le chemin avec l'équivalent de " +
        "`os.path.join(\"/app/bibliotheque\", filename)`. Si `filename` est un chemin **absolu** (commence par `/`), " +
        "le dossier de base `/app/bibliotheque` est totalement ignoré. Essaie " +
        "`?filename=/etc/flag-ancien.txt`.",
      defense:
        "Ne te fie jamais au comportement d'une fonction de jointure de chemin pour « contenir » un accès dans un " +
        "dossier : vérifie explicitement, **après** résolution complète du chemin (avec `os.path.realpath` ou " +
        "équivalent), que le résultat final commence bien par le dossier de base attendu (`os.path.commonpath` ou " +
        "une comparaison de préfixe stricte sur les chemins déjà résolus). Mieux encore : utilise un identifiant " +
        "opaque (pas un chemin) pour désigner le fichier, résolu via une table de correspondance côté serveur plutôt " +
        "que par construction de chemin.",
      hint: "os.path.join('/app/bibliotheque', '/etc/flag-ancien.txt') renvoie '/etc/flag-ancien.txt' en Python — le premier argument est ignoré dès que le second commence par /.",
      flag: "FLAG{os_path_join_ignore_la_base_si_absolu}",
      playPath: "/jouer/lfi-easy",
      order: 3,
    },
    {
      slug: "lfi",
      title: "La Bibliothèque Interdite",
      attackType: "LFI — traversal classique (../)",
      difficulty: "NORMAL",
      points: 100,
      tagline: "Une simple concaténation naïve du chemin, sans normalisation ni contrôle.",
      summary:
        "La traversée de répertoire classique exploite la concaténation naïve d'un chemin de base avec une entrée " +
        "utilisateur contenant des séquences `../` (remonter d'un dossier). Sans normalisation ni vérification après " +
        "résolution, ces séquences permettent de sortir entièrement du dossier prévu.",
      subtypes:
        "- **Traversal relatif classique** (ce challenge) : `../../../etc/...`.\n" +
        "- **os.path.join avec chemin absolu** : voir « Le Scribe Négligent » — variante spécifique à Python, plus " +
        "subtile.\n" +
        "- **Filtre anti-traversal en une seule passe** : voir « L'Archiviste Méfiant » — un filtre naïf peut être " +
        "contourné.",
      body:
        "`GET /api/jouer/lfi?page=<nom>` résout le chemin comme `normalize(\"/app/pages/\" + page)`. Remonte " +
        "suffisamment de niveaux de dossier avec `../` pour sortir de `/app/pages/` et atteindre un autre dossier. " +
        "Essaie `?page=../../secrets/flag.txt`.",
      defense:
        "Normalise toujours le chemin final résolu (suppression des `..` et `.`) **puis** vérifie explicitement " +
        "qu'il reste bien à l'intérieur du dossier de base attendu, avant tout accès au système de fichiers. Une " +
        "normalisation seule, sans cette vérification de confinement après coup, ne suffit pas : elle rend juste le " +
        "chemin plus « propre », pas plus sûr.",
      hint: "normalize('/app/pages/' + '../../secrets/flag.txt') sort du dossier /app/pages/ pour atteindre /secrets/flag.txt.",
      flag: "FLAG{la_traversee_de_chemin_mene_hors_du_dossier_prevu}",
      playPath: "/jouer/lfi",
      order: 4,
    },
    {
      slug: "lfi-hard",
      title: "L'Archiviste Méfiant",
      attackType: "LFI — contournement de filtre anti-traversal en une seule passe",
      difficulty: "DIFFICILE",
      points: 150,
      tagline: "Un filtre retire \"../\" — mais une seule fois, sans répéter l'opération.",
      summary:
        "Un filtre anti-traversal naïf retire les séquences `../` du nom de fichier, mais applique ce remplacement " +
        "**une seule fois** (un seul passage, pas en boucle jusqu'à stabilité). Cela permet de construire une entrée " +
        "où le retrait d'une partie révèle une nouvelle séquence `../` qui n'existait pas littéralement avant le " +
        "filtrage.",
      subtypes:
        "- **Filtre non-récursif (une seule passe)** (ce challenge) : `\"....//\".replace(\"../\", \"\")` ne laisse " +
        "pas `\"\"`, mais `\"../\"` (reste à retirer une deuxième fois, jamais fait).\n" +
        "- **Double encodage URL** : variante où `%2e%2e%2f` décodé une seule fois devient `../` après le filtre, " +
        "pas avant.\n" +
        "- **Normalisation après filtrage** : ici, le filtre s'exécute **avant** la normalisation du chemin, ce qui " +
        "laisse le temps à la séquence reconstruite de survivre jusqu'à la résolution finale.",
      body:
        "`GET /api/jouer/lfi-hard?name=<nom>` retire d'abord toutes les occurrences de `../` (une seule passe), " +
        "puis résout le chemin dans `/app/archives/`. Pour une chaîne comme `....//....//flag.txt`, le remplacement " +
        "d'une seule passe de `../` retire les 3ᵉ-4ᵉ-5ᵉ caractères de chaque groupe de 6, laissant `../../flag.txt` " +
        "— exactement ce qu'il fallait filtrer, maintenant reconstitué. Essaie `?name=....//....//flag.txt`.",
      defense:
        "N'applique jamais un filtre de nettoyage une seule fois sur une entrée qui pourrait se reconstituer après " +
        "coup : applique-le en boucle jusqu'à ce que l'entrée ne change plus (point fixe), ou — bien mieux — ne " +
        "filtre pas du tout et vérifie plutôt le chemin **final normalisé** après résolution complète, en t'assurant " +
        "qu'il reste strictement à l'intérieur du dossier de base attendu.",
      hint: "\"....//....//flag.txt\".replace(/\\.\\.\\//g, \"\") ne donne pas \"flag.txt\" : un seul passage de remplacement global laisse \"../../flag.txt\" en reconstituant deux nouvelles séquences.",
      flag: "FLAG{un_seul_passage_de_filtre_ne_suffit_jamais}",
      playPath: "/jouer/lfi-hard",
      order: 5,
    },
    {
      slug: "ssrf-easy",
      title: "Le Portier Distrait",
      attackType: "SSRF — aucune restriction de chemin",
      difficulty: "FACILE",
      points: 50,
      tagline: "Un aperçu d'URL sans aucune restriction, qui atteint un panneau interne jamais lié.",
      summary:
        "Une falsification de requête côté serveur (SSRF) survient quand une application effectue, à la demande " +
        "d'un utilisateur, une requête réseau côté serveur sans restreindre la destination — ce qui permet " +
        "d'atteindre des ressources internes normalement inaccessibles depuis l'extérieur. " +
        "**Contenu par conception** : le fetch côté serveur de CHRONOS ne peut atteindre que des routes de " +
        "l'application elle-même (jamais une URL arbitraire sur Internet), pour reproduire la leçon sans jamais " +
        "exposer un relais ouvert sur l'infrastructure partagée.",
      subtypes:
        "- **Chemin interne jamais lié** (ce challenge) : la route cible n'est référencée depuis aucune page, mais " +
        "reste accessible si on en devine (ou trouve) le chemin exact.\n" +
        "- **Recon via commentaire HTML** : voir « Le Héraut Naïf » — le chemin est caché dans le code source de la " +
        "page plutôt que donné directement.\n" +
        "- **Contournement de liste noire** : voir « Le Portier Soupçonneux » — une liste noire de chemins/hôtes " +
        "interdits oublie un alias.",
      body:
        "`GET /api/jouer/ssrf-easy/preview?url=<chemin>` récupère côté serveur le contenu de n'importe quel chemin " +
        "de l'application elle-même (jamais un hôte externe). Un panneau d'administration existe à " +
        "`/api/jouer/ssrf-easy/internal-admin`, protégé par un jeton interne que seul le serveur connaît — mais " +
        "accessible via ce relais puisque **lui** connaît le jeton. Essaie " +
        "`?url=/api/jouer/ssrf-easy/internal-admin`.",
      defense:
        "Restreins strictement les destinations qu'un fetch côté serveur initié par une requête utilisateur peut " +
        "atteindre, idéalement via une liste blanche d'hôtes/chemins explicitement autorisés plutôt qu'une absence " +
        "totale de contrôle. Les routes internes sensibles ne devraient jamais être accessibles via un chemin " +
        "prévisible sans authentification dédiée, même si elles ne sont « liées depuis aucune page ».",
      hint: "Essaie /api/jouer/ssrf-easy/internal-admin comme valeur du paramètre url.",
      flag: "FLAG{ssrf_facile_panneau_admin_pivote}",
      playPath: "/jouer/ssrf-easy",
      order: 6,
    },
    {
      slug: "ssrf",
      title: "Le Héraut Naïf",
      attackType: "SSRF — chemin interne découvert via un commentaire HTML",
      difficulty: "NORMAL",
      points: 100,
      tagline: "Un service d'administration existe, son chemin oublié dans un commentaire de debug.",
      summary:
        "Comme le précédent, ce SSRF reste contenu à l'application elle-même. La différence ici : le chemin exact " +
        "du service interne n'est donné nulle part dans les instructions — il faut le trouver par reconnaissance, " +
        "en examinant le **code source HTML** de la page (pas seulement ce qui s'affiche à l'écran), où un commentaire " +
        "de debug oublié avant la mise en production le révèle.",
      subtypes:
        "- **Recon via commentaire HTML** (ce challenge) : information sensible oubliée dans le code source livré au " +
        "client.\n" +
        "- **Recon via fichiers exposés** : variante réelle courante avec des fichiers `.git/`, `.env`, ou des " +
        "sauvegardes oubliées accessibles publiquement.\n" +
        "- **Scan de ports interne via SSRF** : technique réelle (hors périmètre ici) consistant à essayer de " +
        "nombreux chemins/ports internes pour cartographier un réseau depuis l'intérieur.",
      body:
        "Affiche le **code source** de la page `/jouer/ssrf` (clic droit → « Afficher le code source », ou " +
        "Ctrl+U) : un commentaire HTML y révèle le chemin exact d'une route de debug à ne pas garder en production. " +
        "Utilise ensuite `GET /api/jouer/ssrf/preview?url=<ce_chemin>` pour l'atteindre via le relais serveur.",
      defense:
        "Ne laisse jamais de commentaires de debug, de chemins internes ou d'informations sensibles dans le HTML " +
        "livré au client, même « temporairement » — ce code est toujours visible par n'importe quel visiteur via le " +
        "code source de la page. Mets en place une revue systématique avant mise en production pour détecter ce " +
        "type d'oubli, et ne compte jamais sur l'absence de lien visible comme unique protection d'une route sensible.",
      hint: "Regarde le code source HTML de /jouer/ssrf (pas juste ce qui s'affiche) : un commentaire <!-- --> y révèle le chemin exact à utiliser dans le paramètre url du formulaire d'aperçu.",
      flag: "FLAG{ssrf_pivot_vers_un_service_non_lie}",
      playPath: "/jouer/ssrf",
      order: 7,
    },
    {
      slug: "ssrf-hard",
      title: "Le Portier Soupçonneux",
      attackType: "SSRF — contournement de liste noire via un alias de chemin oublié",
      difficulty: "DIFFICILE",
      points: 150,
      tagline: "Une liste noire bloque \"internal\", \"admin\", \"127.0.0.1\", \"localhost\" — mais oublie un alias hérité.",
      summary:
        "Cette fois, une liste noire de sous-chaînes interdites dans le chemin cible (`internal`, `admin`, " +
        "`127.0.0.1`, `localhost`) semble bloquer tout accès direct au service interne. Mais le même service est en " +
        "réalité exposé sous **deux chemins différents** : le chemin « officiel » (bloqué par la liste noire) et un " +
        "ancien alias hérité d'un renommage passé, jamais retiré de l'infrastructure et jamais ajouté à la liste noire.",
      subtypes:
        "- **Alias de chemin hérité oublié** (ce challenge) : même ressource, deux routes, une seule dans la liste " +
        "noire.\n" +
        "- **Alias DNS hérité** : variante réseau réelle (hors périmètre ici) où un ancien nom d'hôte pointe encore " +
        "vers un service interne après un renommage, oublié dans les règles de pare-feu.\n" +
        "- **Normalisation de chemin avant filtrage** : une liste noire sur sous-chaînes peut aussi être contournée " +
        "par un encodage ou une casse différente, selon l'implémentation exacte du filtre.",
      body:
        "`GET /api/jouer/ssrf-hard/preview?url=<chemin>` bloque tout chemin contenant `internal`, `admin`, " +
        "`127.0.0.1` ou `localhost` (en minuscules). Le service protégé existe à " +
        "`/api/jouer/ssrf-hard/internal-admin` (bloqué par la liste noire — contient à la fois `internal` et " +
        "`admin`) mais **aussi** à `/api/jouer/ssrf-hard/legacy-gateway`, un ancien alias qui répond exactement de la " +
        "même façon et ne contient aucun des motifs interdits. Essaie `?url=/api/jouer/ssrf-hard/legacy-gateway`.",
      defense:
        "Les listes noires de sous-chaînes dans des chemins ou des noms d'hôtes sont intrinsèquement fragiles : " +
        "elles ne couvrent que ce dont on se souvient au moment de les écrire, jamais les alias, renommages ou " +
        "chemins équivalents créés ultérieurement. Préfère une liste **blanche** stricte de destinations " +
        "explicitement autorisées, et retire systématiquement les anciens alias/routes dès qu'un service est " +
        "renommé ou déplacé — ne jamais laisser une ancienne route « au cas où » rester active indéfiniment.",
      hint: "Le même service interne répond aussi sur /api/jouer/ssrf-hard/legacy-gateway — un ancien alias qui ne contient aucun des mots bloqués (internal, admin, 127.0.0.1, localhost).",
      flag: "FLAG{blacklist_forgot_the_legacy_alias}",
      playPath: "/jouer/ssrf-hard",
      order: 8,
    },
  ];

  // ---------------------------------------------------------------------
  // AUTHENTIFICATION
  // ---------------------------------------------------------------------
  const authChallenges: ChallengeSeed[] = [
    {
      slug: "bruteforce",
      title: "La Porte sans Verrou",
      attackType: "Authentification — absence de limitation de tentatives",
      difficulty: "FACILE",
      points: 50,
      tagline: "Aucune limite de tentatives sur ce formulaire, et un mot de passe faible à deviner.",
      summary:
        "Sans limitation du nombre de tentatives de connexion (rate-limiting, verrouillage temporaire de compte, " +
        "CAPTCHA progressif), un attaquant peut essayer autant de mots de passe qu'il le souhaite, aussi vite que " +
        "le serveur peut répondre. Combiné à un mot de passe faible et présent dans une liste de mots de passe " +
        "courants, le compte tombe rapidement.",
      subtypes:
        "- **Attaque par dictionnaire** (ce challenge) : essai systématique d'une liste de mots de passe connus.\n" +
        "- **Credential stuffing** : variante réelle utilisant des combinaisons identifiant/mot de passe divulguées " +
        "lors de fuites de données d'autres services.\n" +
        "- **Brute force exhaustif** : essai de toutes les combinaisons possibles (impraticable pour des mots de " +
        "passe suffisamment longs et complexes, contrairement à une simple liste de mots courants).",
      body:
        "`POST /api/jouer/bruteforce/login` avec `{ \"username\": \"admin\", \"password\": \"<essai>\" }` — aucune " +
        "limite de tentatives. Une wordlist est fournie sur `/wordlist.txt` : écris un petit script qui essaie " +
        "chaque mot de passe de la liste jusqu'à obtenir une réponse positive (ou utilise un outil comme Hydra/ffuf " +
        "en pointant vers cette API).",
      defense:
        "Mets en place une limitation stricte des tentatives de connexion : verrouillage temporaire après N échecs, " +
        "délai progressif (`backoff` exponentiel), CAPTCHA après quelques échecs, et surveillance/alerte sur les pics " +
        "de tentatives. Impose également une politique de mots de passe robuste (longueur minimale, vérification " +
        "contre des listes de mots de passe compromis connus) et propose l'authentification à deux facteurs.",
      hint: "Le mot de passe de admin se trouve dans /wordlist.txt — c'est « magicien2024! ».",
      flag: "FLAG{aucune_limite_de_tentatives_aucune_securite}",
      playPath: "/jouer/bruteforce",
      order: 0,
    },
    {
      slug: "session",
      title: "Le Sceau Falsifiable",
      attackType: "Falsification de session — cookie non signé",
      difficulty: "NORMAL",
      points: 100,
      tagline: "Un cookie « maison » : juste du JSON encodé en base64, librement modifiable.",
      summary:
        "Un cookie de session doit toujours être **signé** (ou chiffré) côté serveur pour garantir son intégrité : " +
        "sans signature, un simple encodage réversible comme base64 n'apporte absolument aucune protection contre " +
        "la modification. N'importe qui peut décoder le cookie, changer une valeur (comme un rôle), ré-encoder, et " +
        "le serveur fera entièrement confiance au résultat falsifié.",
      subtypes:
        "- **Cookie non signé, base64 seul** (ce challenge) : encodage réversible confondu à tort avec une protection.\n" +
        "- **Signature faible ou clé prévisible** : variante où une signature existe mais utilise un algorithme " +
        "faible ou une clé secrète devinable/par défaut (ex. clé JWT « secret » laissée en configuration d'exemple).\n" +
        "- **Confusion d'algorithme JWT (`alg: none`)** : variante réelle historique où certaines bibliothèques JWT " +
        "acceptaient un jeton sans aucune signature si l'en-tête l'indiquait.",
      body:
        "Connecte-toi avec `alice / alicepass123` sur `/jouer/session`. Le cookie `session_token` reçu est juste " +
        "`base64(JSON.stringify({ username, role }))` — décode-le (par exemple avec `atob(...)` dans la console du " +
        "navigateur) pour voir sa structure exacte, modifie `\"role\":\"user\"` en `\"role\":\"admin\"`, ré-encode en " +
        "base64, colle la nouvelle valeur dans le champ prévu (qui remplace le cookie), puis clique « 📁 Consulter mon " +
        "dossier ».",
      defense:
        "Utilise toujours un mécanisme de session signé cryptographiquement (JWT signé avec HS256/RS256 et une clé " +
        "secrète robuste, ou un identifiant de session opaque référencé côté serveur dans un store, type Redis). Un " +
        "encodage réversible seul (base64, hex, JSON brut) ne protège jamais l'intégrité d'une donnée : il la rend " +
        "seulement lisible, pas infalsifiable. Marque aussi les cookies de session en `HttpOnly` et `Secure`.",
      hint: "Décode le cookie avec atob(cookieValue) dans la console du navigateur, remplace \"role\":\"user\" par \"role\":\"admin\" dans le JSON obtenu, puis ré-encode avec btoa(...) avant de le recoller.",
      flag: "FLAG{tamper_my_cookie_and_become_admin}",
      playPath: "/jouer/session",
      order: 1,
    },
  ];

  console.log("⚔️ Challenges...");
  for (const [categoryId, list] of [
    [crypto.id, cryptoChallenges],
    [injection.id, injectionChallenges],
    [acces.id, accesChallenges],
    [auth.id, authChallenges],
  ] as const) {
    for (const c of list) {
      await db.challenge.create({
        data: {
          slug: c.slug,
          title: c.title,
          attackType: c.attackType,
          difficulty: c.difficulty,
          points: c.points,
          categoryId,
          tagline: c.tagline,
          summary: c.summary,
          subtypes: c.subtypes,
          body: c.body,
          defense: c.defense,
          hint: c.hint,
          flagHash: fh(c.flag),
          playPath: c.playPath ?? null,
          order: c.order,
        },
      });
    }
  }

  // ---------------------------------------------------------------------
  // FIXTURES — SQLi in-band (ShopProduct / ShopSecret)
  // ---------------------------------------------------------------------
  console.log("🏺 Fixtures SQLi in-band...");
  await db.shopProduct.createMany({
    data: [
      { name: "Fiole de potion de soin", price: 15, description: "Guérit les blessures légères." },
      { name: "Carte de la forêt noire", price: 40, description: "Dessinée par un cartographe borgne." },
      { name: "Dague runique", price: 120, description: "Gravée de runes anciennes." },
      { name: "Tome de sorts mineurs", price: 75, description: "Ne pas lire à voix haute près d'un dragon." },
      { name: "Lanterne enchantée", price: 30, description: "Garantie un an contre les gobelins." },
    ],
  });
  await db.shopSecret.create({
    data: { label: "flag", value: "FLAG{union_select_devoile_le_secret_de_lechoppe}" },
  });

  // ---------------------------------------------------------------------
  // FIXTURES — SQLi blind boolean (BlindSku)
  // ---------------------------------------------------------------------
  console.log("🔨 Fixtures SQLi blind-bool...");
  await db.blindSku.createMany({
    data: [
      { sku: "FORGE-001", name: "Épée courte", available: true },
      { sku: "FORGE-002", name: "Bouclier rond", available: true },
      { sku: "FORGE-003", name: "Heaume cabossé", available: false },
      {
        sku: "FORGE-666",
        name: "Pièce introuvable",
        available: false,
        secretNote: "FLAG{oracle_booleen_extrait_bit_par_bit}",
      },
    ],
  });

  // ---------------------------------------------------------------------
  // FIXTURES — SQLi blind time (CouponCode)
  // ---------------------------------------------------------------------
  console.log("⏳ Fixtures SQLi blind-time...");
  await db.couponCode.createMany({
    data: [
      { code: "SOLDES10", discount: 10 },
      { code: "BOIS20", discount: 20 },
      {
        code: "TRESOR-ALCH",
        discount: 0,
        isSecret: true,
        secretNote: "FLAG{pg_sleep_trahit_le_silence_du_sablier}",
      },
    ],
  });

  // ---------------------------------------------------------------------
  // FIXTURES — NoSQL injection (NosqlAccount)
  // ---------------------------------------------------------------------
  console.log("📖 Fixtures NoSQL...");
  await db.nosqlAccount.createMany({
    data: [
      { username: "guest", password: "guestpass", isAdmin: false },
      {
        username: "admin",
        password: "SuperSecretPass123!",
        isAdmin: true,
        adminNote: "FLAG{loperateur_ne_remplace_jamais_la_validation_de_type}",
      },
    ],
  });

  // ---------------------------------------------------------------------
  // FIXTURES — LFI (LfiVirtualFile)
  // ---------------------------------------------------------------------
  console.log("📚 Fixtures LFI...");
  await db.lfiVirtualFile.createMany({
    data: [
      // lfi (normal) — traversal classique, BASE = /app/pages/
      {
        challengeTag: "lfi",
        logicalPath: "/app/pages/accueil.txt",
        content: "Bienvenue à la taverne CHRONOS. Rien d'intéressant ici.",
      },
      {
        challengeTag: "lfi",
        logicalPath: "/secrets/flag.txt",
        content: "FLAG{la_traversee_de_chemin_mene_hors_du_dossier_prevu}",
      },
      // lfi-easy — os.path.join, BASE = /app/bibliotheque
      {
        challengeTag: "lfi-easy",
        logicalPath: "/app/bibliotheque/almanach.txt",
        content: "Almanach de la taverne : horaires d'ouverture 18h-2h du matin.",
      },
      {
        challengeTag: "lfi-easy",
        logicalPath: "/etc/flag-ancien.txt",
        content: "FLAG{os_path_join_ignore_la_base_si_absolu}",
      },
      // lfi-hard — filtre en une seule passe, BASE = /app/archives/
      {
        challengeTag: "lfi-hard",
        logicalPath: "/app/archives/edit-du-jour.txt",
        content: "Édition du jour : rien à signaler, calme plat à la taverne.",
      },
      {
        challengeTag: "lfi-hard",
        logicalPath: "/flag.txt",
        content: "FLAG{un_seul_passage_de_filtre_ne_suffit_jamais}",
      },
    ],
  });

  // ---------------------------------------------------------------------
  // FIXTURES — IDOR (IdorReceipt / IdorAccount)
  // ---------------------------------------------------------------------
  console.log("🧾 Fixtures IDOR...");
  // ids explicites : le hint/body du challenge y fait référence directement,
  // on ne peut pas laisser l'autoincrement dériver au fil des reseed.
  await db.idorReceipt.createMany({
    data: [
      { id: 1, challengeTag: "idor-easy", item: "Fiole de potion de soin", amount: 15, note: "Merci de votre achat, bon voyage." },
      { id: 2, challengeTag: "idor-easy", item: "Carte de la forêt noire", amount: 40, note: "Livraison par pigeon voyageur." },
      { id: 3, challengeTag: "idor-easy", item: "Dague runique", amount: 120, note: "Fabrication artisanale." },
      { id: 4, challengeTag: "idor-easy", item: "Tome de sorts mineurs", amount: 75, note: "Ne pas lire à voix haute près d'un dragon." },
      { id: 5, challengeTag: "idor-easy", item: "Lanterne enchantée", amount: 30, note: "Garantie un an contre les gobelins." },
      {
        id: 42,
        challengeTag: "idor-easy",
        item: "Coffre scellé du marchand",
        amount: 9999,
        note: "FLAG{aucune_auth_aucun_controle_aucune_limite}",
      },
      { id: 101, challengeTag: "idor", item: "Fiole de potion de soin", amount: 15, note: "Merci de votre achat, bon voyage." },
      { id: 102, challengeTag: "idor", item: "Carte de la forêt noire", amount: 40, note: "Livraison par pigeon voyageur." },
      { id: 103, challengeTag: "idor", item: "Dague runique", amount: 120, note: "Fabrication artisanale." },
      { id: 104, challengeTag: "idor", item: "Tome de sorts mineurs", amount: 75, note: "Ne pas lire à voix haute près d'un dragon." },
      { id: 105, challengeTag: "idor", item: "Lanterne enchantée", amount: 30, note: "Garantie un an contre les gobelins." },
      {
        id: 777,
        challengeTag: "idor",
        item: "Coffre personnel du Conseiller",
        amount: 50000,
        note: "FLAG{connecte_ne_veut_pas_dire_autorise}",
      },
    ],
  });
  // réaligne le compteur d'autoincrement après les insertions à id explicite
  await db.$executeRawUnsafe(
    `SELECT setval(pg_get_serial_sequence('"IdorReceipt"', 'id'), (SELECT MAX(id) FROM "IdorReceipt"))`
  );

  const [aliceHash, bobHash] = await Promise.all([hash("alicepass123"), hash("bobpass123")]);
  await db.idorAccount.createMany({
    data: [
      {
        displayName: "Alice la Rôdeuse",
        username: "alice",
        passwordHash: aliceHash,
        dossier: "Rôdeuse de niveau 12, spécialiste des pièges.",
      },
      {
        displayName: "Bob le Forgeron",
        username: "bob",
        passwordHash: bobHash,
        dossier: "Forgeron de la guilde, répare les armures.",
      },
      {
        displayName: "Le Chancelier",
        username: "chancelier",
        passwordHash: await hash("mot-de-passe-du-chancelier-tres-secret"),
        dossier: "FLAG{bola_get_sans_verification_de_propriete}",
        isChancelier: true,
      },
    ],
  });

  // ---------------------------------------------------------------------
  // FIXTURES — Bruteforce / Session
  // ---------------------------------------------------------------------
  console.log("🚪 Fixtures Bruteforce / Session...");
  await db.bruteforceAccount.create({
    data: {
      username: "admin",
      password: "magicien2024!",
      flagNote: "FLAG{aucune_limite_de_tentatives_aucune_securite}",
    },
  });
  await db.sessionDemoAccount.create({
    data: {
      username: "alice",
      password: "alicepass123",
      role: "user",
      flagNote: "FLAG{tamper_my_cookie_and_become_admin}",
    },
  });

  const totalChallenges = cryptoChallenges.length + injectionChallenges.length + accesChallenges.length + authChallenges.length;
  console.log(`✅ Seed terminé : 4 catégories, ${totalChallenges} challenges.`);
}

main()
  .then(() => db.$disconnect())
  .catch(async (e) => {
    console.error(e);
    await db.$disconnect();
    process.exit(1);
  });
