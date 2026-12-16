"""Aides partagées par les quêtes portées du Grimoire de Polygone (voir PORTAGE.md).

Sans Docker, aucune des isolations réseau du dépôt d'origine n'existe plus
(pas de conteneurs, pas de noms DNS internes, et "127.0.0.1 du serveur" ==
"127.0.0.1 du joueur" puisque c'est la même machine). Ce module recrée juste
assez de frontière pour que la LEÇON (pivoter via le service vulnérable, pas
taper l'URL interne soi-même) reste vraie, sans jamais prétendre à une vraie
isolation réseau :

- SSRF_HOST_MAP : les noms d'hôte "internes" du dépôt d'origine (qui n'existaient
  que dans le DNS docker) sont réécrits ici vers un port local précis.
- SSRF_INTERNAL_HEADER / SSRF_INTERNAL_SECRET : chaque service "interne" refuse
  toute requête qui ne porte pas cet en-tête secret. Seule la fonction
  `fetch_ssrf` (utilisée par les apps SSRF vulnérables) l'ajoute automatiquement
  -- le joueur n'a jamais besoin de le connaître, exactement comme il n'aurait
  jamais eu besoin de connaître une règle de pare-feu Docker.
"""

import re
from urllib.parse import urlparse, urlunparse

import requests

SSRF_INTERNAL_HEADER = "X-Chronos-Internal-Pivot"
SSRF_INTERNAL_SECRET = "s3l-du-titan-ch20n0s-ne-j4m4is-partager"

# Noms "réseau docker" du dépôt d'origine -> port local réel sur cette machine.
SSRF_HOST_MAP = {
    "ssrf-internal": 5101,
    "ssrf-hard-internal": 5102,
    "legacy-api-gateway": 5102,  # même service que ssrf-hard-internal, alias hérité
}


def fetch_ssrf(url, timeout=5):
    """Fait la requête SSRF à la place du joueur -- exactement ce que fait
    l'app vulnérable d'origine (`requests.get(url)`), avec deux ajouts
    nécessaires uniquement parce qu'on n'a plus de Docker pour isoler le
    réseau : (1) un alias "interne" connu est réécrit vers son port local
    réel, (2) un en-tête secret est ajouté pour que le service interne sache
    que CETTE requête vient bien du pivot, pas d'un accès direct du joueur."""
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    target_port = SSRF_HOST_MAP.get(host)
    if target_port:
        userinfo = ""
        if parsed.username:
            userinfo = parsed.username + ((":" + parsed.password) if parsed.password else "") + "@"
        netloc = f"{userinfo}127.0.0.1:{target_port}"
        parsed = parsed._replace(netloc=netloc)
        url = urlunparse(parsed)
    headers = {SSRF_INTERNAL_HEADER: SSRF_INTERNAL_SECRET}
    return requests.get(url, timeout=timeout, headers=headers)


def require_internal_pivot(request):
    """À utiliser par un service "interne" : renvoie un message d'erreur si
    la requête n'a pas été pivotée par `fetch_ssrf`, sinon None."""
    if request.headers.get(SSRF_INTERNAL_HEADER) != SSRF_INTERNAL_SECRET:
        return (
            "Accès direct refusé : ce service n'est, en théorie, joignable que "
            "depuis le réseau interne. Passe par le pivot (SSRF) prévu pour "
            "cette quête -- pas par une requête directe sur ce port.",
            403,
        )
    return None


# ---------------------------------------------------------------------------
# Émulation minimale d'un moteur de requêtes façon MongoDB, pour le challenge
# NoSQL (pas de vraie base Mongo installée). Couvre exactement les opérateurs
# que le cours documente : $ne, $gt, $exists, $regex.
# ---------------------------------------------------------------------------
def _match_operator(actual, condition):
    if not isinstance(condition, dict):
        return actual == condition
    for op, val in condition.items():
        if op == "$ne":
            if actual == val:
                return False
        elif op == "$gt":
            if not (actual is not None and val is not None and actual > val):
                return False
        elif op == "$exists":
            present = actual is not None
            if present != bool(val):
                return False
        elif op == "$regex":
            if not isinstance(actual, str) or re.search(val, actual) is None:
                return False
        else:
            return False
    return True


def mongo_like_find_one(collection, query):
    """`collection` : liste de dicts. `query` : dict champ -> valeur ou opérateur."""
    for doc in collection:
        if all(_match_operator(doc.get(field), cond) for field, cond in query.items()):
            return doc
    return None
