"""Lance CHRONOS en entier dans UNE seule fenêtre : CTFd (8000), l'intranet
VulnCorp (5000), les 19 quêtes portées du Grimoire de Polygone (5001-5019),
et les 2 quêtes-oracles du Grimoire des Chiffres (5020-5021) et les 3
quêtes PHP « Scribes de Verre » (5022-5024), plus deux services "internes" 5101/5102 utilisés par
les quêtes SSRF.
Ctrl+C (ou fermer la fenêtre) arrête tout.
"""

import os
import subprocess
import sys
import time
import urllib.request
import webbrowser

from sync_plugins import sync_plugins

ROOT = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
CTFD_DIR = os.path.join(ROOT, "ctfd")
QUESTS_DIR = os.path.join(ROOT, "quests")
DB_PATH = os.path.join(CTFD_DIR, "CTFd", "ctfd.db")
LOG_PATH = os.path.join(ROOT, "ctfd.log")

# CTFd lancé sans le mode debug de serve.py (pas de rechargeur, pas de débogueur web).
CTFD_CODE = (
    "from gevent import monkey; monkey.patch_all()\n"
    "import logging; logging.getLogger('werkzeug').setLevel(logging.ERROR)\n"
    "from CTFd import create_app\n"
    "create_app().run(host='127.0.0.1', port=8000, threaded=True, debug=False)\n"
)

# (script dans quests/, port principal qu'il sert) -- utilisé pour attendre
# que chaque quête soit prête. ssrf_easy.py sert aussi 5091 en interne, pas
# attendu séparément (démarré par le même process, quasi instantané).
QUEST_APPS = [
    ("sqli.py", 5001),
    ("xss.py", 5002),
    ("cmdi.py", 5003),
    ("lfi.py", 5004),
    ("ssrf.py", 5005),
    ("idor.py", 5006),
    ("bruteforce.py", 5007),
    ("session_quest.py", 5008),
    ("sqli_blind_bool.py", 5009),
    ("sqli_blind_time.py", 5010),
    ("sqli_nosql.py", 5011),
    ("idor_easy.py", 5012),
    ("idor_hard.py", 5013),
    ("xss_easy.py", 5014),
    ("xss_hard.py", 5015),
    ("lfi_easy.py", 5016),
    ("lfi_hard.py", 5017),
    ("ssrf_easy.py", 5018),
    ("ssrf_hard.py", 5019),
    ("hash_trunc.py", 5020),
    ("hash_ext.py", 5021),
    ("php_eval.py", 5022),
    ("php_upload.py", 5023),
    ("php_upload_filtered.py", 5024),
    ("ssrf_internal.py", 5101),
    ("ssrf_hard_internal.py", 5102),
]


def wait_for(url, timeout=60):
    end = time.time() + timeout
    while time.time() < end:
        try:
            urllib.request.urlopen(url, timeout=2)
            return True
        except Exception:
            time.sleep(0.5)
    return False


def main():
    # Recopie les plugins CHRONOS (connexion auto, thème) dans CTFd : un thème
    # modifié dans plugins/ est pris en compte au simple redémarrage.
    sync_plugins()
    if not os.path.exists(DB_PATH):
        print("Première exécution : initialisation de CHRONOS...")
        subprocess.run([PY, os.path.join(ROOT, "seed_ctfd.py")], cwd=ROOT, check=True)

    print(f"Démarrage de CHRONOS ({2 + len(QUEST_APPS)} services)...")
    log = open(LOG_PATH, "w", encoding="utf-8")
    procs = [
        subprocess.Popen([PY, "-c", CTFD_CODE], cwd=CTFD_DIR, stdout=log, stderr=log),
        subprocess.Popen([PY, os.path.join(ROOT, "vulnapp", "app.py")], cwd=ROOT,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL),
    ]
    for script, _port in QUEST_APPS:
        procs.append(subprocess.Popen(
            [PY, os.path.join(QUESTS_DIR, script)], cwd=ROOT,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        ))
    try:
        ok = wait_for("http://127.0.0.1:5000/") and wait_for("http://127.0.0.1:8000/")
        for script, port in QUEST_APPS:
            ok = ok and wait_for(f"http://127.0.0.1:{port}/")
        if not ok or any(p.poll() is not None for p in procs):
            print("Échec du démarrage d'un service. Un port est peut-être déjà utilisé.")
            print(f"Détails dans {LOG_PATH}")
            return 1
        print()
        print("  CHRONOS est ouvert !")
        print("  CHRONOS           : http://127.0.0.1:8000   (admin / Admin123!  -  joueur / joueur123)")
        print("  Cibles Web        : http://127.0.0.1:5000")
        print(f"  Quêtes à serveur dédié : ports 5001-5019 (Polygone), 5020-5021 (Grimoire des Chiffres) et 5022-5024 (Scribes de Verre) — voir README / PORTAGE.md")
        print()
        print("  Ctrl+C ou fermer cette fenêtre pour tout arrêter.")
        webbrowser.open("http://127.0.0.1:8000")
        while all(p.poll() is None for p in procs):
            time.sleep(1)
        print("Un des services s'est arrêté.")
        return 1
    except KeyboardInterrupt:
        print("\nArrêt...")
        return 0
    finally:
        for p in procs:
            # /T : tue aussi le vrai interpréteur lancé par le python.exe du venv.
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        log.close()


if __name__ == "__main__":
    sys.exit(main())
