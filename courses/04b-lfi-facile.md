# Le Scribe Négligent — LFI (Facile)

Challenge cible : **http://localhost:5016/**. Pas besoin de `../` sur ce poste — vraiment.

## Résumé

Ce challenge illustre un piège Python très répandu et très facile à rater en relecture de code :
`os.path.join(base, chemin)` **ignore complètement `base`** si `chemin` est un chemin **absolu**
(commence par `/`). Un développeur qui croit limiter l'accès à un dossier avec `os.path.join` se
trompe totalement si le second argument n'est jamais validé.

## Sous-types

### Path traversal par chemin absolu (ce challenge)
Pas de `../` à empiler, pas de calcul de profondeur — juste donner le chemin absolu du fichier
voulu. Plus simple à comprendre et à exploiter qu'un traversal classique, mais tout aussi grave.

### Path traversal relatif classique (voir `courses/04-lfi-path-traversal.md`)
La variante avec `../` empilés pour remonter l'arborescence depuis un dossier de départ relatif.

## Comment ça marche

```python
>>> import os
>>> os.path.join("/app/bibliotheque", "almanach.txt")
'/app/bibliotheque/almanach.txt'
>>> os.path.join("/app/bibliotheque", "/flag.txt")
'/flag.txt'
```

Le deuxième appel ne concatène RIEN : dès que le second argument commence par `/`, Python
considère qu'il s'agit déjà d'un chemin absolu complet et ABANDONNE le premier argument. Ce
comportement est documenté, volontaire, et totalement ignoré par la plupart des développeurs qui
pensent que `os.path.join` "sécurise" un chemin — ce n'est absolument pas sa fonction : il ne fait
que construire un chemin, jamais le valider.

## 1. Observer le fonctionnement normal

```bash
curl -s "http://localhost:5016/?livre=almanach.txt"
```

## 2. Lire les notes "privées" (décoy) — remarque l'indice qu'elles contiennent

```bash
curl -s "http://localhost:5016/?livre=notes-privees.txt"
```

Le scribe garde un vrai registre scellé, mais "à la racine de la tour" — pas dans le dossier
bibliothèque. Traduction technique : à la racine du système de fichiers du conteneur.

## 3. Donner directement un chemin absolu

```bash
curl -s "http://localhost:5016/?livre=/flag.txt"
```

Aucune séquence `../` n'était nécessaire. `os.path.join("/app/bibliotheque", "/flag.txt")`
renvoie directement `"/flag.txt"`, et le fichier est ouvert tel quel.

## 4. Les messages d'erreur confirment le chemin réellement tenté

```bash
curl -s "http://localhost:5016/?livre=nimportequoi.txt"
```

Le message affiche le chemin complet tenté par le serveur (`/app/bibliotheque/nimportequoi.txt`)
— une fuite d'information précieuse pour confirmer où tu te trouves avant de viser `/flag.txt`.

## 5. Pourquoi ce piège est si fréquent en vrai

```python
# Ce code SEMBLE limiter l'accès à UPLOAD_DIR... mais ne le fait pas du tout :
def get_file(name):
    path = os.path.join(UPLOAD_DIR, name)
    return open(path).read()
```

Ce pattern apparaît dans énormément de code réel — gestion de fichiers uploadés, téléchargement de
rapports, lecture de templates personnalisés. Le réflexe à avoir, autant en attaque qu'en relecture
de code défensive : **`os.path.join` avec un deuxième argument non contrôlé n'empêche jamais de
sortir du dossier prévu — ni avec `../`, ni avec un chemin absolu.**

## Défense

- Après avoir construit le chemin, le **résoudre** (`os.path.realpath`) et vérifier qu'il reste
  bien sous le dossier autorisé — c'est la seule vérification fiable :

```python
import os
base = os.path.realpath("/app/bibliotheque")
target = os.path.realpath(os.path.join(base, livre))
if not target.startswith(base + os.sep):
    return "Accès refusé", 400
```

- Encore mieux : refuser d'emblée toute entrée contenant `/` ou commençant par `/`, puisqu'un nom
  de fichier légitime n'en a jamais besoin — une liste blanche de noms de fichiers autorisés reste
  la solution la plus sûre (voir `courses/04-lfi-path-traversal.md`, section Défense).
- Ne jamais supposer qu'une fonction utilitaire de construction de chemin (`os.path.join`,
  équivalents dans d'autres langages) offre une quelconque garantie de sécurité : elle ne fait que
  manipuler des chaînes de caractères.
