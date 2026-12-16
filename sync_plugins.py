"""Copie les plugins CHRONOS (plugins/) dans CTFd (ctfd/CTFd/plugins/).

`ctfd/` est recloné à neuf par setup.bat (CTFd 3.8.9 « propre ») : tout plugin
CHRONOS doit donc vivre hors de ce dossier et y être recopié, sinon une
réinstallation le perd en silence. Appelé par seed_ctfd.py ET par run.py, pour
qu'un simple redémarrage prenne aussi en compte un thème modifié.
"""

import os
import shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
PLUGINS = ("chronos_autologin", "chronos_theme")


def sync_plugins():
    for name in PLUGINS:
        src = os.path.join(ROOT, "plugins", name)
        dst = os.path.join(ROOT, "ctfd", "CTFd", "plugins", name)
        if os.path.isdir(src):
            shutil.rmtree(dst, ignore_errors=True)
            shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__"))
