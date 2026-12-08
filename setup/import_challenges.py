"""
Configure automatiquement une instance CTFd fraîche : passe l'assistant de
setup (création du CTF + compte admin) si besoin, puis importe les
challenges définis dans challenges.json via l'API CTFd.

Idempotent : si relancé, détecte le setup déjà fait et les challenges déjà
créés (par nom) pour ne pas les dupliquer.
"""
import json
import os
import re
import sys
import time

import requests

CTFD_URL = os.environ.get("CTFD_URL", "http://ctfd:8000")
ADMIN_NAME = os.environ.get("CTFD_ADMIN_NAME", "admin")
ADMIN_EMAIL = os.environ.get("CTFD_ADMIN_EMAIL", "admin@ctf.local")
ADMIN_PASSWORD = os.environ.get("CTFD_ADMIN_PASSWORD", "ChangeMe123!")
CTF_NAME = os.environ.get("CTFD_CTF_NAME", "CTF Apprentissage - Attaques Web")

NONCE_RE = re.compile(r'name=["\']nonce["\']\s+value=["\']([^"\']+)["\']')
NONCE_JS_RE = re.compile(r'csrfNonce[\'"]?\s*[:=]\s*["\']([a-fA-F0-9]+)["\']')
INPUT_NAME_RE = re.compile(r'<(?:input|select)[^>]*\bname=["\']([\w]+)["\'][^>]*>', re.IGNORECASE)


def wait_for_ctfd(session):
    print("En attente de CTFd sur %s ..." % CTFD_URL)
    for _ in range(120):
        try:
            r = session.get(CTFD_URL, timeout=5)
            if r.status_code < 500:
                print("CTFd répond.")
                return
        except requests.RequestException:
            pass
        time.sleep(2)
    print("CTFd ne répond pas, abandon.")
    sys.exit(1)


def extract_nonce(html):
    m = NONCE_RE.search(html)
    if m:
        return m.group(1)
    m = NONCE_JS_RE.search(html)
    if m:
        return m.group(1)
    return None


def run_setup_wizard(session):
    r = session.get(CTFD_URL + "/setup", timeout=10)
    if "nonce" not in r.text and "setup" not in r.url:
        print("Setup déjà effectué (ou page différente), on continue.")
        return
    nonce = extract_nonce(r.text)
    if not nonce:
        print("Setup déjà effectué (pas de formulaire de setup trouvé).")
        return

    print("Formulaire de setup détecté, remplissage automatique...")
    fields = set(INPUT_NAME_RE.findall(r.text))
    data = {name: "" for name in fields}
    data.update({
        "ctf_name": CTF_NAME,
        "ctf_description": "Plateforme d'apprentissage des attaques web courantes.",
        "user_mode": "users",
        "name": ADMIN_NAME,
        "email": ADMIN_EMAIL,
        "password": ADMIN_PASSWORD,
        "ctf_logo": "",
        "ctf_banner": "",
        "ctf_small_icon": "",
        "ctf_theme": "core-beta",
        "challenge_visibility": "private",
        "account_visibility": "public",
        "score_visibility": "public",
        "registration_visibility": "public",
        "verify_emails": "",
        "team_size": "",
        "nonce": nonce,
    })

    resp = session.post(CTFD_URL + "/setup", data=data, timeout=15, allow_redirects=True)
    if resp.status_code >= 400:
        print("Le setup automatique a échoué (HTTP %s)." % resp.status_code)
        print("Terminez l'assistant à la main sur %s/setup puis relancez ce service." % CTFD_URL)
        sys.exit(1)
    print("Setup CTFd effectué (ou déjà fait). Admin: %s / %s" % (ADMIN_EMAIL, ADMIN_PASSWORD))


def login(session):
    r = session.get(CTFD_URL + "/login", timeout=10)
    nonce = extract_nonce(r.text)
    data = {"name": ADMIN_EMAIL, "password": ADMIN_PASSWORD}
    if nonce:
        data["nonce"] = nonce
    session.post(CTFD_URL + "/login", data=data, timeout=10)


def get_csrf_nonce(session):
    r = session.get(CTFD_URL + "/challenges", timeout=10)
    nonce = extract_nonce(r.text)
    if not nonce:
        r = session.get(CTFD_URL + "/", timeout=10)
        nonce = extract_nonce(r.text)
    return nonce


def api_headers(nonce):
    return {"Content-Type": "application/json", "CSRF-Token": nonce or ""}


def existing_challenge_names(session, nonce):
    r = session.get(CTFD_URL + "/api/v1/challenges?view=admin", headers=api_headers(nonce), timeout=10)
    if r.status_code != 200:
        return {}
    return {c["name"]: c["id"] for c in r.json().get("data", [])}


def create_challenge(session, nonce, chal):
    payload = {
        "name": chal["name"],
        "category": chal["category"],
        "description": chal["description"],
        "value": chal["value"],
        "state": "visible",
        "type": "standard",
    }
    r = session.post(CTFD_URL + "/api/v1/challenges", headers=api_headers(nonce), json=payload, timeout=10)
    if r.status_code not in (200, 201):
        print("Erreur création challenge %s: %s %s" % (chal["name"], r.status_code, r.text[:300]))
        return None
    return r.json()["data"]["id"]


def add_flag(session, nonce, challenge_id, flag):
    payload = {"challenge_id": challenge_id, "content": flag, "type": "static"}
    r = session.post(CTFD_URL + "/api/v1/flags", headers=api_headers(nonce), json=payload, timeout=10)
    if r.status_code not in (200, 201):
        print("Erreur ajout flag pour challenge %s: %s %s" % (challenge_id, r.status_code, r.text[:300]))


def main():
    session = requests.Session()
    wait_for_ctfd(session)
    run_setup_wizard(session)
    login(session)
    nonce = get_csrf_nonce(session)
    if not nonce:
        print("Impossible d'obtenir un jeton CSRF — vérifiez les identifiants admin.")
        sys.exit(1)

    with open(os.path.join(os.path.dirname(__file__), "challenges.json")) as f:
        challenges = json.load(f)

    existing = existing_challenge_names(session, nonce)
    for chal in challenges:
        if chal["name"] in existing:
            print("Challenge déjà présent, ignoré : %s" % chal["name"])
            continue
        chal_id = create_challenge(session, nonce, chal)
        if chal_id is not None:
            add_flag(session, nonce, chal_id, chal["flag"])
            print("Challenge créé : %s (id=%s)" % (chal["name"], chal_id))

    print("Import terminé. Connectez-vous sur %s avec %s / %s" % (CTFD_URL, ADMIN_EMAIL, ADMIN_PASSWORD))


if __name__ == "__main__":
    main()
