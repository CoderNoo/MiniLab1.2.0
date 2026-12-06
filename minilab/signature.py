"""Signature des mises à jour (Ed25519, norme RFC 8032), sans bibliothèque externe.

Une mise à jour en ligne n'est installée que si son fichier de description porte la signature de la clé de
signature de l'auteur.  Deux clés publiques sont connues du programme :
  - la clé de signature, qui signe chaque mise à jour ;
  - la clé de secours, gardée hors ligne, qui sert seulement à remplacer la clé de signature (perte, vol)
    ou à annoncer une adresse de repli.
Une clé publique est une simple suite d'octets : elle ne contient aucune information personnelle.
"""
import hashlib
import json
import os
import re

from . import donnees

# Clés publiques (64 caractères hexadécimaux chacune).  Vides = signature non exigée (versions de développement).
CLE_SIGNATURE = "4d00a355a0c11433ad9fa2b79e1de471b0ed27828db963fce2af2da5388f8e2d"
CLE_SECOURS = "95972e943de06f5b19542c9ca189c613513bbb613a8e148c9703e889b77f0881"

P = 2 ** 255 - 19
L = 2 ** 252 + 27742317777372353535851937790883648493
D = -121665 * pow(121666, P - 2, P) % P
I = pow(2, (P - 1) // 4, P)


def _inv(x):
    return pow(x, P - 2, P)


def _recover_x(y, sign):
    if y >= P:
        return None
    x2 = (y * y - 1) * _inv(D * y * y + 1) % P
    if x2 == 0:
        return None if sign else 0
    x = pow(x2, (P + 3) // 8, P)
    if (x * x - x2) % P:
        x = x * I % P
    if (x * x - x2) % P:
        return None
    return P - x if (x & 1) != sign else x


_GY = 4 * _inv(5) % P
_GX = _recover_x(_GY, 0)
G = (_GX, _GY, 1, _GX * _GY % P)
ZERO = (0, 1, 1, 0)


def _add(a, b):
    A, B = (a[1] - a[0]) * (b[1] - b[0]) % P, (a[1] + a[0]) * (b[1] + b[0]) % P
    C, E = 2 * a[3] * b[3] * D % P, 2 * a[2] * b[2] % P
    e, f, g, h = B - A, E - C, E + C, B + A
    return (e * f % P, g * h % P, f * g % P, e * h % P)


def _mul(s, point):
    result = ZERO
    while s:
        if s & 1:
            result = _add(result, point)
        point = _add(point, point)
        s >>= 1
    return result


def _equal(a, b):
    return (a[0] * b[2] - b[0] * a[2]) % P == 0 and (a[1] * b[2] - b[1] * a[2]) % P == 0


def _compress(point):
    zi = _inv(point[2])
    x, y = point[0] * zi % P, point[1] * zi % P
    return int.to_bytes(y | ((x & 1) << 255), 32, "little")


def _decompress(data):
    if len(data) != 32:
        return None
    y = int.from_bytes(data, "little")
    sign = y >> 255
    y &= (1 << 255) - 1
    x = _recover_x(y, sign)
    return None if x is None else (x, y, 1, x * y % P)


def _hash_int(data):
    return int.from_bytes(hashlib.sha512(data).digest(), "little")


def _expand(seed):
    h = hashlib.sha512(seed).digest()
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= 1 << 254
    return a, h[32:]


def public_key(seed):
    return _compress(_mul(_expand(seed)[0], G))


def sign(seed, message):
    a, prefix = _expand(seed)
    pub = _compress(_mul(a, G))
    r = _hash_int(prefix + message) % L
    R = _compress(_mul(r, G))
    s = (r + _hash_int(R + pub + message) * a) % L
    return R + int.to_bytes(s, 32, "little")


def verify(pub, message, signature):
    if len(pub) != 32 or len(signature) != 64:
        return False
    A, R = _decompress(pub), _decompress(signature[:32])
    if A is None or R is None:
        return False
    s = int.from_bytes(signature[32:], "little")
    if s >= L:
        return False
    h = _hash_int(signature[:32] + pub + message) % L
    return _equal(_mul(s, G), _add(R, _mul(h, A)))


# ---------------------------------------------------------------- règles de confiance de MiniLab
def _hex(value, size):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{%d}" % (size * 2), value.lower()):
        return None
    return bytes.fromhex(value)


def enabled():
    return bool(_hex(CLE_SIGNATURE, 32) and _hex(CLE_SECOURS, 32))


def _state():
    stored = donnees.load("cles.json", {})
    return stored if isinstance(stored, dict) else {}


def signing_key():
    """Clé de signature en vigueur : celle d'origine, ou celle qui l'a remplacée (annonce signée par la clé de secours)."""
    stored = _state()
    return _hex(stored.get("signature"), 32) or _hex(CLE_SIGNATURE, 32)


def update_message(version, url, sha256):
    return f"minilab-update-v1\n{version}\n{url}\n{sha256.lower()}".encode()


def rotation_message(new_key, serial):
    return f"minilab-rotate-v1\n{new_key.lower()}\n{serial}".encode()


def mirror_message(url):
    return f"minilab-mirror-v1\n{url}".encode()


def apply_announcements(info):
    """Retient, si elles sont signées par la clé de secours, le remplacement de la clé de signature et l'adresse de repli."""
    recovery = _hex(CLE_SECOURS, 32)
    stored = _state()
    changed = False
    rotation = info.get("rotation")
    if isinstance(rotation, dict):
        new_key, serial, sig = str(rotation.get("key", "")), rotation.get("serial"), _hex(str(rotation.get("signature", "")), 64)
        if (_hex(new_key, 32) and isinstance(serial, int) and serial > int(stored.get("serial", 0)) and sig
                and verify(recovery, rotation_message(new_key, serial), sig)):
            stored.update(signature=new_key.lower(), serial=serial)
            changed = True
    mirror = info.get("repli")
    if isinstance(mirror, dict):
        url, sig = str(mirror.get("url", "")), _hex(str(mirror.get("signature", "")), 64)
        if url.startswith("https://") and sig and verify(recovery, mirror_message(url), sig) and stored.get("repli") != url:
            stored["repli"] = url
            changed = True
    if changed:
        donnees.save("cles.json", stored)


def check_manifest(info):
    """Lève ValueError si la description d'une mise à jour n'est pas signée par l'auteur."""
    if not enabled():
        return
    apply_announcements(info)
    sig = _hex(str(info.get("signature", "")), 64)
    ok = sig and verify(signing_key(), update_message(info["version"], info["url"], info["sha256"]), sig)
    if not ok:
        raise ValueError("Cette mise à jour n'est pas signée par l'auteur de MiniLab : elle est refusée. "
                         "Rien n'a été installé. Téléchargez de nouveau MiniLab depuis le lien officiel.")


def mirror():
    url = _state().get("repli")
    return url if isinstance(url, str) and url.startswith("https://") else None
