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


# ---------------------------------------------------------------------------
# Moteur PHP SIMULÉ, partagé par les quêtes "Les Scribes de Verre" (royaumes
# Injection et Fichiers). Comme le shell de cmdi.py, RIEN n'est réellement
# exécuté : aucun interpréteur PHP n'est lancé, aucun `subprocess`, aucun
# `eval`/`exec` Python sur l'entrée. On interprète à la main le tout petit
# sous-ensemble de PHP que les quêtes documentent, pour que la LEÇON (une
# entrée qui atteint `system()`/`eval()` donne l'exécution de commande) reste
# vraie et attaquable, sans jamais exposer la machine hôte.
#
# Fonctions "système" PHP reconnues -> déléguées à un faux shell Linux. Le
# comportement observable (ce que renvoie `cat /flag.txt`, quelles fonctions
# exécutent) est fidèle ; le reste renvoie une erreur PHP crédible.
# ---------------------------------------------------------------------------

PHP_POWERED_BY = "PHP/7.4.33"

_PHP_FAKE_FILES = ["flag.txt", "index.php", "config.php", "upload.php"]
# Les fonctions PHP qui atteignent un shell (le cœur de la leçon RCE).
_PHP_SHELL_FUNCS = ("system", "shell_exec", "passthru", "exec", "popen", "proc_open")


def php_fake_shell(cmd, flag_text):
    """Faux shell Linux : `cat /flag.txt` (ou `flag.txt`) renvoie `flag_text`."""
    cmd = (cmd or "").strip().strip("'\"")
    parts = cmd.split()
    if not parts:
        return ""
    prog, args = parts[0], parts[1:]
    if prog in ("ls", "dir"):
        return "\n".join(_PHP_FAKE_FILES)
    if prog in ("cat", "type", "more", "less", "head", "tail"):
        out = []
        for a in args or ["(stdin)"]:
            base = a.lstrip("./").split("/")[-1]
            if base == "flag.txt":
                out.append(flag_text)
            elif base in _PHP_FAKE_FILES:
                out.append(f"[contenu de {a} : rien d'intéressant]")
            else:
                out.append(f"{prog}: {a}: No such file or directory")
        return "\n".join(out)
    if prog == "whoami":
        return "www-data"
    if prog == "id":
        return "uid=33(www-data) gid=33(www-data) groups=33(www-data)"
    if prog == "pwd":
        return "/var/www/html"
    if prog == "echo":
        return " ".join(args)
    if prog == "uname":
        return "Linux grimoire 6.1.0 x86_64 GNU/Linux"
    return f"sh: 1: {prog}: not found"


def _php_read_file(path, flag_text):
    base = (path or "").strip().strip("'\"").lstrip("./").split("/")[-1]
    if base == "flag.txt":
        return flag_text
    if base in _PHP_FAKE_FILES:
        return f"[contenu de {base} : rien d'intéressant]"
    return ""


def php_eval_expr(expr, flag_text):
    """Évalue UNE expression PHP façon `eval("return $x;")`. Ne gère que ce que
    le cours documente : les appels système, readfile/file_get_contents, echo,
    phpinfo(), les backticks, et une petite arithmétique entière (la
    "calculatrice" légitime). Tout le reste -> message d'erreur PHP."""
    import re as _re

    expr = (expr or "").strip().rstrip(";").strip()
    if not expr:
        return ""

    # backticks : `cat /flag.txt`
    m = _re.fullmatch(r"`([^`]*)`", expr)
    if m:
        return php_fake_shell(m.group(1), flag_text)

    # appel de fonction simple : nom( 'arg' )
    m = _re.fullmatch(r"(\w+)\s*\((.*)\)", expr, _re.S)
    if m:
        name, raw_arg = m.group(1), m.group(2).strip()
        arg = raw_arg.strip().strip("'\"")
        if name in _PHP_SHELL_FUNCS:
            return php_fake_shell(arg, flag_text)
        if name in ("readfile", "file_get_contents", "fgets", "fread", "show_source", "highlight_file"):
            return _php_read_file(arg, flag_text)
        if name == "phpinfo":
            return f"phpinfo()\nPHP Version => {PHP_POWERED_BY}\nSystem => Linux grimoire 6.1.0"
        if name in ("print", "echo", "printf", "print_r", "var_dump"):
            return arg
        return f"PHP Warning: Call to undefined function {name}()"

    # arithmétique entière (la calculatrice "normale")
    if _re.fullmatch(r"[\d\s+\-*/().]+", expr):
        try:
            # pas d'eval Python : évaluateur arithmétique maison
            return str(_safe_arith(expr))
        except Exception:
            return "PHP Parse error: syntax error"

    # chaîne littérale
    m = _re.fullmatch(r"""['"](.*)['"]""", expr, _re.S)
    if m:
        return m.group(1)

    return "PHP Parse error: syntax error, unexpected token"


def _safe_arith(expr):
    """Évalue une expression arithmétique entière sans `eval` (AST en liste
    blanche : seuls les opérateurs + - * / et les parenthèses)."""
    import ast as _ast
    import operator as _op

    ops = {_ast.Add: _op.add, _ast.Sub: _op.sub, _ast.Mult: _op.mul,
           _ast.Div: _op.floordiv, _ast.USub: _op.neg, _ast.UAdd: _op.pos}

    def ev(node):
        if isinstance(node, _ast.Expression):
            return ev(node.body)
        if isinstance(node, _ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, _ast.BinOp) and type(node.op) in ops:
            return ops[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, _ast.UnaryOp) and type(node.op) in ops:
            return ops[type(node.op)](ev(node.operand))
        raise ValueError("refusé")

    return ev(_ast.parse(expr, mode="eval"))


_PHP_BLOCK_RE = None


def php_render(source, params, flag_text):
    """"Exécute" une page PHP : repère les blocs de code PHP et remplace chacun
    par sa sortie, en laissant l'HTML autour intact. Reconnaît trois ouvertures :
    `<?php ... ?>`, `<?= ... ?>` et la balise HÉRITÉE `<script language="php">
    ... </script>` (acceptée par PHP 5, supprimée en PHP 7.0 -- c'est tout
    l'intérêt de la quête "difficile"). `$_GET['x']` / `$_REQUEST['x']` sont
    résolus depuis `params`."""
    import re as _re

    global _PHP_BLOCK_RE
    if _PHP_BLOCK_RE is None:
        _PHP_BLOCK_RE = _re.compile(
            r"<\?php(?P<a>.*?)\?>"
            r"|<\?=(?P<b>.*?)\?>"
            r"|<script\s+language\s*=\s*['\"]?php['\"]?\s*>(?P<c>.*?)</script>",
            _re.S | _re.I,
        )

    def run_block(code):
        out = []
        for stmt in code.split(";"):
            stmt = stmt.strip()
            if not stmt:
                continue
            m = _re.fullmatch(r"(?:echo|print)\s+(.*)", stmt, _re.S)
            expr = m.group(1) if m else stmt
            # résout $_GET['k'] / $_REQUEST['k'] / $_POST['k']
            expr = _re.sub(
                r"\$_(?:GET|POST|REQUEST)\s*\[\s*['\"](\w+)['\"]\s*\]",
                lambda mm: repr(str(params.get(mm.group(1), ""))),
                expr,
            )
            out.append(php_eval_expr(expr, flag_text))
        return "\n".join(o for o in out if o)

    def repl(m):
        code = m.group("a") or m.group("b") or m.group("c") or ""
        return run_block(code)

    return _PHP_BLOCK_RE.sub(repl, source)
