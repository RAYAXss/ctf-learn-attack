# Les Reçus du Marchand — IDOR (Facile)

Challenge cible : **http://localhost:5012/**. Aucun compte, aucun mot de passe — ce site n'a même
pas de notion d'utilisateur connecté.

## Résumé

C'est la forme la plus simple d'IDOR qui existe : une ressource (ici un reçu de commande) est
accessible par un identifiant numérique, et **absolument rien** — ni session, ni cookie, ni clé
API — ne protège son accès. Si tu connais ou devines l'id, tu lis la ressource. Pas besoin de
contourner une vérification : il n'y en a aucune à contourner.

## Sous-types

### IDOR sans authentification (ce challenge)
Le cas le plus extrême : la ressource est protégée par la seule difficulté à deviner son
identifiant ("security through obscurity"). Dès qu'un numéro fuite (dans un email, un lien
partagé, ou simplement par énumération), l'objet est entièrement exposé.

### IDOR avec authentification (voir `courses/06-idor.md`)
Version plus réaliste : il faut être connecté, mais le serveur ne vérifie pas que l'objet demandé
t'appartient. C'est le poste "Le Coffre du Voisin".

## 1. Observer le fonctionnement normal

```bash
curl -s http://localhost:5012/ -d "client=Test&items=1x Pomme" | grep -o '/recu/[0-9]*'
```

Le site te renvoie un lien vers TON reçu, par exemple `/recu/5`. Rien ne t'empêche de visiter un
autre numéro.

## 2. Énumérer les reçus existants

```bash
for i in $(seq 1 10); do
  echo "=== reçu $i ==="
  curl -s "http://localhost:5012/recu/$i"
  echo
done
```

Le reçu `#1` est le tout premier jamais créé — souvent un reçu de test oublié par l'équipe qui a
mis le site en ligne. Regarde ce qu'il contient.

## 3. robots.txt confirme le problème

```bash
curl -s http://localhost:5012/robots.txt
```

Une entrée `Disallow: /recu/1` révèle, sans le vouloir, que ce chemin précis existe et que
quelqu'un préférerait qu'il ne soit pas indexé par les moteurs de recherche — un signal classique
qu'il contient quelque chose de sensible.

## 4. Pourquoi c'est si répandu en vrai

Beaucoup de services pensent (à tort) qu'un identifiant "difficile à deviner" ou simplement non
public suffit comme protection :

- Liens de partage de documents (`/doc/482910`) sans vérification de propriétaire.
- Factures ou bons de commande envoyés par email avec un lien direct, jamais révoqué.
- Exports PDF générés à la demande, numérotés séquentiellement.

Dans tous ces cas, le réflexe à avoir en tant qu'attaquant : **si tu vois un numéro dans une URL,
essaie de le changer.**

## Défense

- La règle d'or : toute ressource qui n'est pas publique par nature doit être protégée par une
  **authentification** ET une **autorisation** (vérifier que le demandeur a le droit sur CET
  objet précis), jamais par la seule discrétion de son identifiant.
- Correction minimale pour ce challenge : exiger une connexion, associer chaque reçu à un
  propriétaire, et vérifier `reçu.owner == session["user"]` avant de le renvoyer :

```python
@app.route("/recu/<int:rid>")
def receipt(rid):
    if "user" not in session:
        return "Connexion requise", 401
    r = RECEIPTS.get(rid)
    if not r or r["owner"] != session["user"]:
        return "Accès refusé", 403
    return render_template_string(RECEIPT_PAGE, id=rid, r=r)
```

- Un identifiant non devinable (UUID) réduit le risque d'énumération, mais ne remplace jamais un
  vrai contrôle d'accès — voir le poste "Le Registre du Chancelier" pour la nuance.
