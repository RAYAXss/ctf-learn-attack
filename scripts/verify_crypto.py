"""Vérifie que chaque chiffré/encodage précalculé dans challenges_data.py (CRYPTO)
déchiffre/décode bien vers le flag attendu (FLAGS). Purement offline : aucun
service n'a besoin d'être démarré, SAUF pour les deux quêtes à oracle
(hash-trunc, hash-ext) dont on vérifie seulement la cohérence des constantes
internes (pas de requête HTTP).

Usage (depuis le dossier CHRONOS) :  ctfd\\.venv\\Scripts\\python scripts\\verify_crypto.py
"""

import base64
import hashlib
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from challenges_data import CRYPTO, FLAGS, wrapped  # noqa: E402

FAILURES = []


def check(name, got, expected):
    status = "ok" if got == expected else "FAIL"
    if got != expected:
        FAILURES.append(name)
    print(f"[{status}] {name}")
    if got != expected:
        print(f"       attendu : {expected!r}")
        print(f"       obtenu  : {got!r}")


def verify_base64():
    decoded = base64.b64decode(CRYPTO["cr_base64_cipher"]).decode()
    check("cr_base64", decoded, wrapped("cr_base64"))


def verify_caesar():
    shift = CRYPTO["cr_caesar_shift"]
    out = []
    for ch in CRYPTO["cr_caesar_cipher"]:
        if ch.isalpha():
            base = ord("A") if ch.isupper() else ord("a")
            out.append(chr((ord(ch) - base - shift) % 26 + base))
        else:
            out.append(ch)
    check("cr_caesar", "".join(out), wrapped("cr_caesar"))


def verify_hash_md5():
    check("cr_hash (md5)", hashlib.md5(FLAGS["cr_hash"].encode()).hexdigest(), CRYPTO["cr_hash_md5"])


def verify_vigenere():
    key = CRYPTO["cr_vigenere_key"]
    out = []
    ki = 0
    for ch in CRYPTO["cr_vigenere_cipher"]:
        if ch.isalpha():
            base = ord("A") if ch.isupper() else ord("a")
            k = ord(key[ki % len(key)].upper()) - ord("A")
            out.append(chr((ord(ch) - base - k) % 26 + base))
            ki += 1
        else:
            out.append(ch)
    check("cr_vigenere", "".join(out), wrapped("cr_vigenere"))


def verify_xor_stacked():
    hex_layer = base64.b64decode(CRYPTO["cr_xor_cipher_b64"]).decode()
    raw = bytes.fromhex(hex_layer)
    key = CRYPTO["cr_xor_key"].encode()
    plain = bytes(b ^ key[i % len(key)] for i, b in enumerate(raw)).decode()
    check("cr_xor (empilé)", plain, wrapped("cr_xor"))


def verify_rsa_factorable():
    p, q, e, c, n = CRYPTO["cr_rsa_p"], CRYPTO["cr_rsa_q"], CRYPTO["cr_rsa_e"], CRYPTO["cr_rsa_c"], CRYPTO["cr_rsa_n"]
    assert p * q == n, "p*q != n"
    phi = (p - 1) * (q - 1)
    d = pow(e, -1, phi)
    m = pow(c, d, n)
    check("cr_rsa (factorable)", str(m), FLAGS["cr_rsa"])


def _int_to_text(m):
    return m.to_bytes((m.bit_length() + 7) // 8, "big").decode()


def verify_rsa_cuberoot():
    n, e, c = CRYPTO["cr_rsa3_n"], CRYPTO["cr_rsa3_e"], CRYPTO["cr_rsa3_c"]
    m = int.from_bytes(wrapped("cr_rsa3").encode(), "big")
    assert pow(m, e, n) == c, "m**e != c (wrap-around ou mauvaise valeur)"

    lo, hi = 0, 1
    while hi ** e < c:
        hi *= 2
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if mid ** e <= c:
            lo = mid
        else:
            hi = mid - 1
    check("cr_rsa3 (racine cubique)", _int_to_text(lo), wrapped("cr_rsa3"))


def verify_rsa_common_modulus():
    n1, n2 = CRYPTO["cr_rsa_common_n1"], CRYPTO["cr_rsa_common_n2"]
    e, c1 = CRYPTO["cr_rsa_common_e"], CRYPTO["cr_rsa_common_c1"]
    p = math.gcd(n1, n2)
    assert p not in (1, n1, n2), "gcd(n1, n2) ne révèle pas un facteur partagé"
    q1 = n1 // p
    phi1 = (p - 1) * (q1 - 1)
    d1 = pow(e, -1, phi1)
    m = pow(c1, d1, n1)
    check("cr_rsa_common (gcd)", _int_to_text(m), wrapped("cr_rsa_common"))


def verify_hashtrunc_oracle():
    sys.path.insert(0, os.path.join(ROOT, "quests"))
    import hash_trunc  # noqa: E402

    assert hash_trunc.PUBLISHED_PREFIX == hashlib.sha256(hash_trunc.SECRET_TOKEN.encode()).hexdigest()[:4]
    # une collision triviale : le jeton lui-même doit toujours matcher son propre préfixe.
    with hash_trunc.app.test_request_context():
        pass
    digest = hashlib.sha256(hash_trunc.SECRET_TOKEN.encode()).hexdigest()
    check("cr_hashtrunc (oracle, auto-collision)", digest[:4], hash_trunc.PUBLISHED_PREFIX)


def verify_hashext_oracle():
    sys.path.insert(0, os.path.join(ROOT, "quests"))
    import hash_ext  # noqa: E402

    extension = b";role=admin"
    secret_len = len(hash_ext.SECRET)
    total_len = secret_len + len(hash_ext.ORIGINAL_MESSAGE)
    # Bourrage MD attendu après le message original (pas la vraie attaque --
    # juste une vérification de cohérence des constantes publiées par l'oracle).
    ml_bits = total_len * 8
    pad_len = (56 - (total_len + 1) % 64) % 64
    glue = b"\x80" + b"\x00" * pad_len + ml_bits.to_bytes(8, "big")
    forged = hash_ext.ORIGINAL_MESSAGE + glue + extension
    assert hash_ext._check(forged.hex(), hashlib.sha256(hash_ext.SECRET + forged).hexdigest())
    print("[ok] cr_hashext (oracle, forgerie de contrôle)")


if __name__ == "__main__":
    verify_base64()
    verify_caesar()
    verify_hash_md5()
    verify_vigenere()
    verify_xor_stacked()
    verify_rsa_factorable()
    verify_rsa_cuberoot()
    verify_rsa_common_modulus()
    verify_hashtrunc_oracle()
    verify_hashext_oracle()

    if FAILURES:
        print(f"\n{len(FAILURES)} échec(s) : {', '.join(FAILURES)}")
        sys.exit(1)
    print("\nTout le Grimoire des Chiffres est cohérent.")
