---
name: CHRONOS
description: Observatoire du temps — un CTF local pour apprendre le hacking éthique, royaume par royaume.
colors:
  night-deep: "#060a16"
  night: "#0a1020"
  night-plate: "#10182d"
  night-raised: "#172242"
  line: "#22304f"
  brass: "#c9a45c"
  brass-light: "#e8c886"
  brass-ink: "#1b1408"
  ivory: "#efe8d8"
  text-muted: "#a9b3ca"
  text-faint: "#7f8aa6"
  verdigris: "#6cc3a6"
  ember: "#e2725b"
  realm-0: "#e8c886"
  realm-1: "#8cc99a"
  realm-2: "#e0995a"
  realm-3: "#a7b7cc"
  realm-4: "#e2725b"
  realm-5: "#d8c690"
  realm-6: "#6fa8ec"
  realm-7: "#74d3c6"
typography:
  display:
    fontFamily: "Bodoni Moda, Didot, Bodoni 72, Georgia, serif"
    fontSize: "clamp(3.2rem, 7.4vw, 6rem)"
    fontWeight: 700
    lineHeight: 0.95
    letterSpacing: "0.06em"
  headline:
    fontFamily: "Bodoni Moda, Didot, Bodoni 72, Georgia, serif"
    fontSize: "clamp(2.2rem, 4vw, 3.2rem)"
    fontWeight: 600
    letterSpacing: "-0.01em"
  title:
    fontFamily: "Bodoni Moda, Didot, Bodoni 72, Georgia, serif"
    fontSize: "1.25rem"
    fontWeight: 600
    lineHeight: 1.25
  body:
    fontFamily: "Hanken Grotesk, system-ui, Segoe UI, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.6
  body-long:
    fontFamily: "Hanken Grotesk, system-ui, Segoe UI, sans-serif"
    fontSize: "1.02rem"
    fontWeight: 400
    lineHeight: 1.72
  label:
    fontFamily: "Hanken Grotesk, system-ui, Segoe UI, sans-serif"
    fontSize: "0.85rem"
    fontWeight: 600
  mono:
    fontFamily: "ui-monospace, Cascadia Code, Consolas, SFMono-Regular, Menlo, monospace"
    fontSize: "1.05rem"
    letterSpacing: "0.02em"
rounded:
  code: "4px"
  field: "6px"
  plate: "10px"
  window: "12px"
  pill: "999px"
spacing:
  gap-sm: "12px"
  gutter: "24px"
  section-sm: "56px"
  section: "72px"
  container: "1180px"
components:
  button-primary:
    backgroundColor: "{colors.brass}"
    textColor: "{colors.brass-ink}"
    rounded: "{rounded.pill}"
    padding: "0.85rem 1.5rem"
    typography: "{typography.body}"
  button-ghost:
    backgroundColor: "transparent"
    textColor: "{colors.ivory}"
    rounded: "{rounded.pill}"
    padding: "0.85rem 1.5rem"
  challenge-plate:
    backgroundColor: "{colors.night-plate}"
    textColor: "{colors.ivory}"
    rounded: "{rounded.plate}"
    padding: "18px 18px 16px"
  challenge-plate-solved:
    backgroundColor: "{colors.night-plate}"
    textColor: "{colors.verdigris}"
    rounded: "{rounded.plate}"
  flag-input:
    backgroundColor: "{colors.night-deep}"
    textColor: "#ffe7b3"
    rounded: "{rounded.field}"
    padding: "0.8rem 1rem"
    typography: "{typography.mono}"
  realm-number:
    textColor: "{colors.realm-0}"
    rounded: "{rounded.pill}"
    size: "40px"
  topic-chip:
    rounded: "{rounded.pill}"
    padding: "4px 12px"
    typography: "{typography.label}"
  nav-link:
    textColor: "{colors.text-muted}"
    rounded: "{rounded.pill}"
    padding: ".45rem .85rem"
---

# Design System: CHRONOS

## Overview

**Creative North Star: "L'Observatoire du temps"**

Une nuit d'observatoire, bleu encre profond, où chaque élément est un instrument gravé : filets de laiton fins, graduations, numéros de royaume cerclés comme les heures d'un astrolabe. Le cadran de l'accueil est la carte de progression ; huit royaumes, une aiguille qui pointe le prochain. Le thème habille le core CTFd sans le modifier (surcharge `chronos.css` / `chronos.js`), tout est auto-hébergé.

La densité est calme : un seul titre gravé par écran, du texte ivoire sur nuit, le laiton réservé à l'action et à l'instrument. Chaque royaume porte sa propre teinte, posée par `data-cat`, qui colore numéro, sujet, failles et barres sans jamais remplacer le laiton comme couleur d'action.

**Key Characteristics:**
- Fond nuit en dégradé avec ciel étoilé discret (canvas fixe derrière le contenu).
- Bodoni Moda gravé pour les titres, Hanken Grotesk pour tout le reste, mono pour flags et code.
- Laiton = action et instrument ; vert-de-gris = résolu ; braise = difficile/erreur.
- Numéros de royaume en cercles fins, teinte du royaume.
- Cartes de quête en « plaques gravées » : double filet intérieur.
- Mouvement en ease-out exponentiel, un seul moment orchestré (l'accueil), reduced-motion respecté.

## Colors

Nuit bleu encre en quatre paliers, un laiton à deux tons, un ivoire chaud, et huit teintes de royaume.

### Primary
- **Laiton** (brass): dégradé des boutons primaires (du #ecd096 vers le laiton), anneaux et graduations du cadran, sélection de texte, filets.
- **Laiton clair** (brass-light): liens, aiguille et moyeu du cadran, onglet actif, focus, pastille de nav courante.
- **Encre de laiton** (brass-ink): texte posé sur le laiton.

### Secondary
- **Vert-de-gris** (verdigris): exclusivement l'état « résolu » (plaque, libellé, sceau qui se brise) et le bouton succès.
- **Braise** (ember): difficulté « Difficile », alertes d'erreur, vote négatif.

### Tertiary
- **Teintes de royaume** (realm-0 à realm-7): une par catégorie, exposée en `--accent` via `data-cat`. S'applique au numéro cerclé, à la puce de sujet, à la puce de faille, aux barres de progression du parcours, à la bordure des plaques et à l'onglet de cours actif, toujours en mélange léger (`color-mix` 8–35 %) sauf le texte.

### Neutral
- **Nuit profonde** (night-deep): fond de page bas, champs de saisie, blocs de code.
- **Nuit** (night): fond principal.
- **Nuit de plaque** (night-plate): cartes, modales, menus.
- **Nuit relevée** (night-raised): survol des nœuds du cadran, bouton info.
- **Filet** (line): toutes les bordures neutres et séparateurs.
- **Ivoire** (ivory): texte principal et titres.
- **Texte atténué** (text-muted): texte secondaire, liens de nav au repos.
- **Texte pâle** (text-faint): placeholders, unités (« pts »), pied de page.

### Named Rules
**The Brass Is Action Rule.** Le laiton marque ce qu'on peut faire (CTA, lien, focus, onglet actif) et l'instrument ; il ne sert pas de remplissage décoratif. Les royaumes ne l'usurpent pas : leur teinte identifie, elle ne pousse pas à cliquer.

**The Verdigris Means Solved Rule.** Le vert-de-gris est réservé à « résolu ». Ne l'utilisez pas pour un succès générique ou une décoration.

**The Locked Dark Rule.** Les variables Bootstrap sont fixées dans les deux états `data-bs-theme` : l'interface reste nuit quel que soit le bouton de thème. Tout composant CTFd non restylé hérite de ces valeurs.

## Typography

**Display Font:** Bodoni Moda (repli Didot, Bodoni 72, Georgia)
**Body Font:** Hanken Grotesk (repli system-ui, Segoe UI)
**Label/Mono Font:** mono système (Cascadia Code, Consolas…)

**Character:** Un Didone gravé d'instrument scientifique contre une grotesque nette et lisible ; le contraste dit « ancien observatoire » sans sacrifier la lecture d'un débutant.

### Hierarchy
- **Display** (700, clamp 3.2–6rem, 0.95, +0.06em): uniquement le wordmark CHRONOS de l'accueil, lettre par lettre.
- **Headline** (600, clamp 2.2–3.2rem, -0.01em): titre de page (Les Défis, Les Cours). Titres de section en clamp 1.8–2.4rem ; titre de royaume 1.6rem.
- **Title** (600, 1.12–1.35rem, 1.25–1.3): nom de quête sur la plaque, nom de royaume, titres h3 de cours et d'étape. Toujours en Bodoni.
- **Body** (400, 1rem, 1.6): interface. Intros limitées à 62–66ch, lede à 34ch.
- **Body long** (400, 1.02–1.06rem, 1.72): énoncés de quête (max 70ch) et cours, en ivoire assourdi (#dcd6c8 / #d3cdbf).
- **Label** (600, 0.82–0.92rem): difficulté, puces de sujet et de faille, compteurs. Casse normale, sans espacement élargi.
- **Mono** (1.05rem, +0.02em): champ du flag et code, ligatures coupées.

### Named Rules
**The Numerals Are Engraved Rule.** Numéros de royaume, points et valeurs chiffrées sont en Bodoni gras ; les compteurs en texte utilisent `tabular-nums`.

**The One Voice Rule.** Une seule sans-serif : Hanken Grotesk force la main au core CTFd (Raleway écarté du jumbotron).

## Layout

Conteneur centré de 1180px, gouttière 24px (18px sous 720px). Sections espacées de 72px (56px sur mobile). Accueil : hero en grille deux colonnes (0.9fr / 1.1fr), texte à gauche, cadran à droite (max 720px) ; sous 991px le cadran passe au-dessus (380px puis 300px sous 720px, libellés de royaumes masqués). Les trois gestes en trois colonnes reliées par un filet laiton horizontal, empilées avec filet vertical sur mobile. Le parcours des royaumes est une liste à filets (numéro · nom/sujet · failles · compte · flèche) qui se replie en trois lignes. Défis : royaumes toujours dans l'ordre 0 → 7, grille de plaques de quête. Cours : sommaire collant de 260px à gauche + panneau ; sous 991px le sommaire devient une bande défilante horizontale.

## Elevation & Depth

Profondeur tonale d'abord (quatre paliers de nuit), filets ensuite. Les ombres sont rares et toujours chaudes ou teintées du royaume, jamais grises dures : elles apparaissent sous le CTA laiton et au survol des plaques, et sous les fenêtres modales sous forme d'ombre portée très diffuse. Le flou d'arrière-plan est réservé à la barre de navigation et au voile des modales.

### Shadow Vocabulary
- **Lueur laiton** (`0 8px 24px -8px rgba(201,164,92,.55)` + reflet `0 1px 0 rgba(255,255,255,.35) inset`): bouton primaire au repos ; s'amplifie au survol.
- **Plaque gravée** (`inset 0 0 0 4px var(--night), inset 0 0 0 5px color-mix(in srgb,var(--accent) 18%,transparent)`): double filet intérieur des plaques de quête et des cartes de sous-type.
- **Plaque levée** (ajoute `0 18px 40px -18px color-mix(in srgb,var(--accent) 55%,transparent)`): survol/focus d'une plaque, avec translateY(-4px).
- **Fenêtre** (`0 40px 100px -30px rgba(0,0,0,.8)`): fenêtre de quête et modale des règles.

### Named Rules
**The Lift On Intent Rule.** Au repos, tout est à plat sur la nuit ; l'élévation n'arrive qu'au survol ou au focus (−2px boutons, −4px plaques).

## Shapes

Deux familles : le cercle (numéros de royaume, badges d'étape, runes des règles, nœuds du cadran, boutons et puces en pilule) et le rectangle doucement arrondi (plaques 10px, fenêtres 12px, champs 6px, code 4px). Les bordures sont des filets de 1px ; le laiton à 38 % d'opacité (`brass-line`) pour les contours d'instrument, le filet neutre pour la structure. Les indices sont encadrés d'un filet en pointillé laiton.

## Components

### Buttons
- **Shape:** pilule (999px).
- **Primary:** dégradé vertical #ecd096 → laiton, texte encre de laiton, filet #f0d9a6, Hanken 600 1rem, padding 0.85rem 1.5rem, flèche SVG 18px à droite.
- **Hover / Focus:** translateY(-2px) et lueur laiton amplifiée, ease-out 0.25s ; retour à 0 sur :active. Focus global : contour laiton clair 2px décalé de 3px.
- **Ghost:** transparent, texte ivoire, filet `brass-line` ; au survol, filet laiton clair et voile laiton 7 %.
- **Submit du flag:** même dégradé laiton mais rayon de champ (6px), 700.

### Chips
- **Puce de sujet:** pilule, label 0.85rem 600, texte teinte du royaume sur fond teinte 12 %.
- **Puce de faille:** rectangle 6px, 0.82rem 600, texte teinte sur fond 11 % + filet 28 %.
- **Lien de quête (cours):** pilule sur night-plate, filet neutre, flèche → en teinte du royaume qui glisse de 3px au survol.

### Cards / Containers
- **Plaque de quête:** rayon 10px, dégradé night-plate → night, filet teinté du royaume (30 %), double filet intérieur gravé. Ligne 1 : difficulté (label coloré : Facile vert, Normal laiton, Difficile braise, Tutoriel laiton) à gauche, points Bodoni + « pts » pâle à droite ; ligne 2 : titre Bodoni puis puce de faille.
- **Résolue:** dégradé mêlé de vert-de-gris 14 %, filet vert-de-gris 45 %, libellé « Résolue ».
- **Définition de cours / encadré règle d'or:** fond teinte 5–8 % sur night-plate, filet teinté ou `brass-line`, rayon 6–10px, padding 20–22px.
- **Contenu verrouillé:** flou 7px, voile dégradé de nuit, cadenas dessiné en CSS laiton.

### Inputs / Fields
- **Style:** fond nuit profonde, filet neutre, rayon 6px, texte ivoire, placeholder texte pâle.
- **Focus:** filet laiton + halo `0 0 0 3px rgba(201,164,92,.22)`.
- **Champ du flag:** mono 1.05rem, texte #ffe7b3, filet `brass-line`, padding 0.8rem 1rem.

### Navigation
- Barre translucide nuit (78 %) avec flou 10px et filet laiton en pied. Marque : astrolabe SVG 26px laiton clair + CHRONOS Bodoni 700, +0.2em ; l'aiguille tourne de 135° au survol. Liens en pilule, texte atténué → ivoire sur voile laiton 8 % ; page courante en laiton clair. Menu réduit à Cours, Défis, Règles, langue, thème.
- **Onglets (fenêtre de quête):** soulignement 2px laiton clair sur l'actif, sans fond.
- **Sommaire des cours:** boutons à numéro cerclé 28px ; l'actif prend fond teinte 10 % et numéro plein.

### Le cadran (signature)
Astrolabe SVG : anneaux laiton à 45 %, graduations (majeures 1.6px), deux anneaux qui tournent très lentement (240s / 160s inverse), huit nœuds de royaume posés comme des heures avec arc de progression en teinte du royaume, nœud « prochain » auréolé, aiguille laiton clair qui balaie jusqu'au prochain royaume (2s ease-out). Légende en pilule dessous : « Prochain royaume : N — Sujet ».

## Do's and Don'ts

### Do:
- **Do** poser toute couleur de catégorie via `data-cat` et `--accent`, en mélanges légers (8–35 %) sur la nuit.
- **Do** utiliser Bodoni Moda pour tout titre, numéro de royaume et valeur en points ; Hanken Grotesk pour le reste.
- **Do** garder les numéros de royaume en cercles fins de la teinte du royaume.
- **Do** utiliser l'easing `cubic-bezier(.16,1,.3,1)` et couper rotations, balayages et entrées sous `prefers-reduced-motion: reduce`.
- **Do** dessiner les icônes en SVG au trait (ou en CSS), couleur laiton ou teinte du royaume.

### Don't:
- **Don't** laisser un composant suivre la bascule clair/sombre de CTFd : la nuit est fixe.
- **Don't** utiliser le vert-de-gris pour autre chose que « résolu ».
- **Don't** ajouter d'ombre grise dure ou décalée : les ombres sont diffuses, chaudes ou teintées.
- **Don't** poser des surtitres en capitales espacées au-dessus des titres ; les libellés restent en casse normale.
- **Don't** introduire une deuxième sans-serif (Raleway du core inclus).
