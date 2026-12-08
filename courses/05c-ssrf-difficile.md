# Le Portier Soupçonneux — SSRF avec Liste Noire Contournable (Difficile)

Challenge cible : **http://localhost:5019/**. Cette fois, une vraie protection réseau existe.

## Résumé

Contrairement aux deux autres postes SSRF, ce service filtre activement les hôtes dangereux :
`internal`, `127.0.0.1`, `localhost`, `169.254`, `0.0.0.0`, et le nom exact du service interne sont
tous bloqués. Le problème n'est pas l'absence de protection, mais sa nature : une **liste noire**
de noms d'hôte ne peut bloquer que ce qu'elle connaît — et un service peut être joignable sous
**plusieurs noms**.

## Sous-types

### Contournement de liste noire par alias réseau (ce challenge)
Le service cible a été renommé un jour, mais son ancien nom DNS a été conservé "pour ne rien
casser" chez d'éventuels clients internes qui s'en servaient encore — un cas extrêmement courant
en entreprise. La liste noire, mise à jour pour le nouveau nom, ignore totalement l'ancien.

### Autres contournements de liste noire d'hôte (connaissances générales, non applicables tels
quels ici, mais à connaître)
- Encodage de l'adresse IP : décimal (`2130706433` = `127.0.0.1`), octal (`0177.0.0.1`), hex
  (`0x7f.0.0.1`), ou mélangé (`127.1`, forme courte équivalente à `127.0.0.1`).
- IPv6 : `[::1]` est l'équivalent loopback de `127.0.0.1`, souvent oublié dans une liste noire
  pensée uniquement en IPv4.
- DNS rebinding : un nom de domaine public dont la résolution DNS change entre le moment de la
  vérification et le moment de la requête réelle (la liste noire valide une IP publique, puis le
  DNS change de réponse juste avant l'appel réel).
- Redirection HTTP : une URL publique autorisée qui répond par un `302 Found` vers une adresse
  interne — si le client HTTP suit les redirections automatiquement, le filtre initial est contourné.

## 1. Confirmer que le filtre fonctionne

```bash
curl -s "http://localhost:5019/?url=http://ssrf-hard-internal:5000/internal/flag"
# -> "Hôte bloqué par la politique de sécurité réseau."
curl -s "http://localhost:5019/?url=http://127.0.0.1:5000/internal/flag"
# -> bloqué aussi
```

Le filtre réagit bien dès qu'il reconnaît un nom ou motif qu'il surveille.

## 2. Chercher un deuxième chemin vers la même ressource

En reconnaissance réseau réelle (DNS interne, fichiers de configuration, anciens tickets
d'infrastructure, outils de service discovery comme Consul), on découvrirait qu'un service peut
posséder plusieurs alias DNS simultanés sur le même réseau. Ici, l'indice est donné directement
dans le cours : le service interne répond aussi sous le nom `legacy-api-gateway`, conservé après
un renommage.

## 3. Exploiter via l'alias non filtré

```bash
curl -s "http://localhost:5019/?url=http://legacy-api-gateway:5000/internal/flag"
```

`legacy-api-gateway` ne contient aucun des motifs de la liste noire (`internal`, `127.0.0.1`,
`localhost`, `169.254`, `0.0.0.0`, `ssrf-hard-internal`) — la requête passe, atteint EXACTEMENT le
même service que celui bloqué à l'étape 1, et renvoie le flag.

## 4. Pourquoi ce scénario est si réaliste

Dans une vraie infrastructure :
- Un service migré garde souvent son ancien nom DNS en `CNAME` pour ne pas casser d'intégrations
  oubliées.
- Un même service peut être exposé sous plusieurs noms pour des raisons de load-balancing, de
  migration progressive, ou simplement d'historique d'équipe.
- Les équipes sécurité qui maintiennent une liste noire de noms d'hôte la mettent rarement à jour
  en même temps que les équipes infra créent de nouveaux alias — ces deux informations vivent
  souvent dans des systèmes différents, gérés par des équipes différentes.

## Défense

- **Ne jamais filtrer un SSRF par liste noire de noms d'hôte.** Filtrer par **liste blanche** de
  destinations explicitement autorisées (et encore mieux, par adresse IP résolue, pas par nom) :

```python
import ipaddress, socket
from urllib.parse import urlparse

ALLOWED_HOSTS = {"api.exemple-partenaire.com"}  # liste blanche explicite, pas une liste noire

def is_allowed(url):
    host = urlparse(url).hostname
    if host not in ALLOWED_HOSTS:
        return False
    ip = ipaddress.ip_address(socket.gethostbyname(host))
    return not (ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved)
```

- Résoudre le nom d'hôte en adresse IP et vérifier CETTE adresse (pas la chaîne de caractères du
  nom) contre les plages privées/loopback/link-local — un alias DNS ne change pas l'IP réelle du
  service, donc cette vérification résiste au contournement par renommage.
- Isoler réellement les services internes au niveau réseau (segmentation, pare-feu, réseau Docker
  dédié sans route vers l'extérieur) : la défense en profondeur signifie ne jamais compter sur un
  SEUL filtre applicatif, aussi soigné soit-il, pour empêcher un pivot réseau.
- Nettoyer les alias DNS obsolètes dès qu'un service est renommé, plutôt que de les laisser "au cas
  où" indéfiniment.
