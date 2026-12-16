# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
Débutants en cybersécurité offensive (inferred from README) : quelqu'un qui ne connaît rien au CTF
doit comprendre en quelques secondes quel est l'objectif et comment progresser (confirmé par
l'utilisateur, 2026-12-16). Usage solo, sur sa propre machine, dans un navigateur de bureau.

## Product Purpose
CHRONOS est une plateforme CTF d'entraînement 100 % locale (CTFd + cibles Flask volontairement
vulnérables). Le joueur ouvre une quête, attaque une cible locale, trouve un flag `flag{...}`,
le soumet, puis lit l'explication de la faille et de sa correction. Succès : le joueur sait
quoi faire sans lire de documentation et apprend la faille réelle derrière chaque quête.

## Positioning
Un royaume fantastique (Elyndor, observé par le Titan Chronos) où chaque quête est une vraie
vulnérabilité web ou crypto, avec cours par catégorie et explication déverrouillée seulement
après la victoire. Tout tourne hors ligne, sans compte.

## Operating Context
- Lancement par `start.bat` ; CTFd sur http://127.0.0.1:8000, cibles sur les ports 5000-5021.
- Connexion automatique sur un compte partagé `joueur` (plugin `chronos_autologin`).
- 40 quêtes en 8 catégories (0 tutoriel, 1 repérage, 2 authentification, 3 contrôle d'accès,
  4 injection, 5 fichiers, 6 cryptographie, 7 SSRF), page `/cours` par catégorie.

## Capabilities and Constraints
- Interface = thème `core` de CTFd 3.8.9, reskinné par CSS/JS injecté (`theme_header`) et un
  plugin d'assets ; pas de build front (pas de Node/Yarn). `ctfd/` est recloné, donc rien ne
  doit être modifié dedans.
- Aucune ressource distante : polices et images auto-hébergées.
- Indices payants (20 % des points), quête 0 gratuite qui donne 20 points de départ.
- Interface en français.

## Brand Commitments
- Le nom de l'application est **CHRONOS**, seul (pas d'acronyme développé, pas de titre
  « Elyndor » en page d'accueil) — demandé par l'utilisateur, 2026-12-16.
- Les noms de quêtes fantasy restent, mais la faille réelle doit être visible à côté.

## Evidence on Hand
Contenu réel : `challenges_data.py` (40 quêtes, énoncés, indices, explications), cours dans
`seed_ctfd.py` (`COURSES`). Aucune statistique d'usage, aucun témoignage : n'en inventer aucun.

## Product Principles
1. Le prochain geste est toujours évident : commencer, continuer, soumettre.
2. La faille réelle est nommée, le décor fantasy ne la cache jamais.
3. Rien n'est spoilé avant la victoire.
4. Tout reste local et éthique : on n'attaque que les cibles d'entraînement.
