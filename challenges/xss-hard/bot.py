"""
Bot "conseiller" — relit les pétitions transmises au Conseil.
Il navigue avec un vrai navigateur (Playwright/Chromium) et porte un cookie
de session contenant le flag. Si la pétition contient un vecteur qui
contourne le filtre de liste noire ET s'exécute malgré la CSP, le flag
part vers /collect et apparaît sur /leaks.
"""
import os
import time
import requests
from playwright.sync_api import sync_playwright

TARGET_URL = os.environ.get("TARGET_URL", "http://xss-hard-web:5000")


def get_flag_cookie_value():
    r = requests.get(f"{TARGET_URL}/internal/conseiller-flag-cookie-value", timeout=5)
    return r.json()["cookie_value"]


def main():
    cookie_value = None
    while cookie_value is None:
        try:
            cookie_value = get_flag_cookie_value()
        except Exception:
            print("en attente du service web...")
            time.sleep(2)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--no-sandbox"])
        while True:
            try:
                resp = requests.get(f"{TARGET_URL}/internal/submissions", timeout=5)
                submissions = resp.json().get("submissions", [])
            except Exception as e:
                print("erreur en recuperant les submissions:", e)
                time.sleep(3)
                continue

            for sub in submissions:
                context = browser.new_context()
                domain = TARGET_URL.split("//", 1)[1].split(":")[0]
                context.add_cookies([{
                    "name": "conseiller_session",
                    "value": cookie_value,
                    "domain": domain,
                    "path": "/",
                    "httpOnly": False,
                }])
                page = context.new_page()
                try:
                    page.goto(f"{TARGET_URL}/petition/{sub['petition_id']}", timeout=10000)
                    page.wait_for_timeout(2000)
                except Exception as e:
                    print("erreur de navigation:", e)
                finally:
                    context.close()
                    try:
                        requests.post(f"{TARGET_URL}/internal/submissions/{sub['id']}/done", timeout=5)
                    except Exception:
                        pass

            time.sleep(3)


if __name__ == "__main__":
    main()
