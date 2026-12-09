# ⏳ CHRONOS — la taverne hors du temps

CHRONOS est un CTF (Capture The Flag) pédagogique sur le thème bois/fantasy/magie : 28 quêtes de
sécurité offensive (cryptographie, injections, contrôle d'accès, authentification), un backend réel
(Next.js + PostgreSQL via Prisma) avec vérification des flags et des comptes joueurs côté serveur, et
un système de **potion magique** : boire la potion révèle un indice mais plafonne définitivement la
quête à 50% de ses points.

Toutes les vulnérabilités sont réellement exploitables, mais **contenues** à l'application elle-même :
aucune commande système réelle n'est jamais exécutée (injection de commande simulée dans un faux
shell en mémoire), et le SSRF ne peut jamais atteindre une URL externe arbitraire (uniquement des
routes internes de CHRONOS, protégées par un jeton que seul le relais serveur connaît). L'application
est donc sûre à déployer publiquement, y compris sur l'infrastructure partagée de Vercel.

## Format des flags

Toutes les réponses suivent le format `FLAG{...}` : le serveur accepte n'importe quel texte soumis
tant qu'il contient `flag{...}` (insensible à la casse) quelque part — colle la phrase entière si tu
veux, seul ce qui est entre les accolades compte.

## Catégories et quêtes (28 au total)

- **🔐 Cryptographie** (9) — César, MD5 non salé, RSA factorisable, Vigenère, hash tronqué (16 bits),
  RSA racine cubique (e=3), XOR empilé + encodages, extension de longueur SHA-256, RSA module commun
  (GCD).
- **💉 Injections** (8) — SQLi in-band (UNION), SQLi blind booléenne, SQLi blind temporelle, injection
  NoSQL, XSS réfléchie, XSS stockée (vol de cookie via bot admin), XSS + contournement CSP/liste noire,
  injection de commande (shell simulé).
- **🔓 Contrôle d'accès** (9) — IDOR sans auth, IDOR authentifié non autorisé, IDOR BOLA (JWT isolé +
  annuaire), LFI (`os.path.join`), LFI traversal classique, LFI filtre une passe, SSRF sans
  restriction, SSRF via recon HTML, SSRF contournement de liste noire (alias).
- **🔑 Authentification** (2) — Bruteforce (wordlist fournie), falsification de cookie de session non
  signé.

## Stack technique

- **Next.js 16** (App Router, TypeScript, Tailwind CSS v4)
- **PostgreSQL** + **Prisma ORM 7** (adaptateur `@prisma/adapter-pg`)
- Sessions **JWT** (`jose`) en cookie `httpOnly`, mots de passe hashés avec **bcrypt**
- Flags vérifiés côté serveur par hash SHA-256 (jamais envoyés en clair au client)

## Développement local

```bash
npm install
cp .env.example .env   # renseigner DATABASE_URL et AUTH_SECRET
npx prisma migrate dev
npm run db:seed
npm run dev
```

Variables d'environnement requises (`.env`) :

```
DATABASE_URL="postgresql://user:password@localhost:5432/chronos?schema=public"
AUTH_SECRET="une-chaine-aleatoire-d-au-moins-16-caracteres"
```

## Déploiement sur Vercel

1. Crée une base PostgreSQL managée (Vercel Postgres / Prisma Postgres / Neon / Supabase...).
2. Sur Vercel, importe ce dépôt et configure les variables d'environnement `DATABASE_URL` et
   `AUTH_SECRET` (génère `AUTH_SECRET` avec `openssl rand -base64 32`).
3. Déploie — `postinstall` lance automatiquement `prisma generate`. Avant le premier déploiement (ou
   après tout changement de schéma), applique les migrations sur la base de production :
   ```bash
   DATABASE_URL="<url-de-prod>" npx prisma migrate deploy
   ```
4. Peuple la base avec les 28 quêtes et leurs fixtures :
   ```bash
   DATABASE_URL="<url-de-prod>" npx tsx prisma/seed.ts
   ```

## Avertissement

Ce projet est strictement destiné à l'apprentissage de la sécurité offensive/défensive dans un
environnement isolé et consentant. N'utilise jamais ces techniques contre un système que tu n'es pas
explicitement autorisé à tester.
