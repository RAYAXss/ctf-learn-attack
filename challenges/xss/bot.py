"""
Bot "admin" — simule un administrateur qui relit les pastes signalés.
Il navigue avec un vrai navigateur (Playwright/Chromium) et porte un cookie
de session contenant le flag. Si le paste contient un XSS qui exfiltre
document.cookie, le flag part vers /collect et apparaît sur /leaks.
"""
import time
import requests
from playwright.sync_api import sync_playwright

TARGET_URL = __import__("os").environ.get("TARGET_URL", "http://xss-web:5000")


def get_flag_cookie_value():
    r = requests.get(f"{TARGET_URL}/internal/admin-flag-cookie-value", timeout=5)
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
                resp = requests.get(f"{TARGET_URL}/internal/reports", timeout=5)
                reports = resp.json().get("reports", [])
            except Exception as e:
                print("erreur en recuperant les reports:", e)
                time.sleep(3)
                continue

            for rep in reports:
                context = browser.new_context()
                domain = TARGET_URL.split("//", 1)[1].split(":")[0]
                context.add_cookies([{
                    "name": "admin_session",
                    "value": cookie_value,
                    "domain": domain,
                    "path": "/",
                    "httpOnly": False,
                }])
                page = context.new_page()
                try:
                    page.goto(f"{TARGET_URL}/paste/{rep['paste_id']}", timeout=10000)
                    page.wait_for_timeout(2000)
                except Exception as e:
                    print("erreur de navigation:", e)
                finally:
                    context.close()
                    try:
                        requests.post(f"{TARGET_URL}/internal/reports/{rep['id']}/done", timeout=5)
                    except Exception:
                        pass

            time.sleep(3)


if __name__ == "__main__":
    main()
