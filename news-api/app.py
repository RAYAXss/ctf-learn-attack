"""
Micro-service d'actus sécu pour le portail Polygone.

Récupère le catalogue CISA KEV (Known Exploited Vulnerabilities) — la liste
officielle des vulnérabilités activement exploitées dans la nature — et
l'expose en JSON normalisé pour l'onglet "Actus" du portail.

Pas de clé API requise, c'est un flux public : https://www.cisa.gov/known-exploited-vulnerabilities-catalog

Honnêteté des données : si le flux en direct est injoignable (réseau
sortant bloqué, CISA down...), le service sert le dernier résultat mis en
cache sur disque avec son horodatage réel, ou répond une liste vide avec un
message d'erreur explicite — jamais de fausses actus pour "faire joli".
"""
import datetime
import json
import os
import threading
import time

import requests
from flask import Flask, jsonify

FEED_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
CACHE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache.json")
REFRESH_SECONDS = int(os.environ.get("REFRESH_SECONDS", "3600"))
FEED_LIMIT = 40

app = Flask(__name__)
state_lock = threading.Lock()
state = {"status": "empty", "fetched_at": None, "items": [], "error": None}


def normalize(raw):
    vulns = sorted(
        raw.get("vulnerabilities", []),
        key=lambda v: v.get("dateAdded") or "",
        reverse=True,
    )
    items = []
    for v in vulns[:FEED_LIMIT]:
        cve = v.get("cveID", "")
        title = "{} {} — {}".format(
            v.get("vendorProject", ""), v.get("product", ""), v.get("vulnerabilityName", "")
        ).strip()
        items.append({
            "id": cve,
            "title": title,
            "summary": v.get("shortDescription", ""),
            "dateAdded": v.get("dateAdded"),
            "dueDate": v.get("dueDate"),
            "ransomware": (v.get("knownRansomwareCampaignUse") or "").strip().lower() == "known",
            "link": "https://nvd.nist.gov/vuln/detail/" + cve if cve else None,
        })
    return items


def load_disk_cache():
    if not os.path.exists(CACHE_PATH):
        return None
    try:
        with open(CACHE_PATH, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def save_disk_cache(payload):
    try:
        with open(CACHE_PATH, "w", encoding="utf-8") as f:
            json.dump(payload, f)
    except Exception:
        pass  # pas bloquant : au pire on perd le cache disque, pas le service


def fetch_once():
    try:
        r = requests.get(FEED_URL, timeout=10)
        r.raise_for_status()
        raw = r.json()
        items = normalize(raw)
        payload = {
            "status": "live",
            "fetched_at": datetime.datetime.utcnow().isoformat() + "Z",
            "items": items,
            "error": None,
        }
        with state_lock:
            state.update(payload)
        save_disk_cache(payload)
    except Exception as e:
        with state_lock:
            cached = load_disk_cache()
            if cached:
                state.update(cached)
                state["status"] = "cache"
                state["error"] = "Flux en direct injoignable, affichage du dernier résultat connu : " + str(e)
            else:
                state["status"] = "empty"
                state["items"] = []
                state["error"] = "Impossible de contacter cisa.gov pour le moment : " + str(e)


def refresh_loop():
    while True:
        fetch_once()
        time.sleep(REFRESH_SECONDS)


@app.route("/api/feed")
def api_feed():
    with state_lock:
        return jsonify({
            "status": state["status"],
            "fetched_at": state["fetched_at"],
            "items": state["items"],
            "error": state["error"],
        })


@app.route("/api/health")
def health():
    return jsonify({"ok": True})


if __name__ == "__main__":
    threading.Thread(target=refresh_loop, daemon=True).start()
    app.run(host="0.0.0.0", port=5000)
