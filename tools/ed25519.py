# EH3D-SPEC - tools/ed25519.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
"""Small Ed25519 (RFC 8032) in pure Python, for test vectors and checks only.

It is slow and not constant time. Never use it with a real secret key.
"""
import hashlib

P = 2**255 - 19
L = 2**252 + 27742317777372353535851937790883648493
D = -121665 * pow(121666, -1, P) % P
SQRT_M1 = pow(2, (P - 1) // 4, P)


def _recover_x(y, sign):
    if y >= P:
        return None
    x2 = (y * y - 1) * pow(D * y * y + 1, -1, P) % P
    if x2 == 0:
        return None if sign else 0
    x = pow(x2, (P + 3) // 8, P)
    if (x * x - x2) % P:
        x = x * SQRT_M1 % P
    if (x * x - x2) % P:
        return None
    if (x & 1) != sign:
        x = P - x
    return x


def _add(a, b):
    x1, y1, z1, t1 = a
    x2, y2, z2, t2 = b
    e = (y1 - x1) * (y2 - x2) % P
    f = (y1 + x1) * (y2 + x2) % P
    g = 2 * t1 * t2 * D % P
    h = 2 * z1 * z2 % P
    i, j, k, m = f - e, h - g, h + g, f + e
    return (i * j % P, k * m % P, j * k % P, i * m % P)


def _mul(n, point):
    result = (0, 1, 1, 0)
    while n:
        if n & 1:
            result = _add(result, point)
        point = _add(point, point)
        n >>= 1
    return result


_GY = 4 * pow(5, -1, P) % P
_GX = _recover_x(_GY, 0)
G = (_GX, _GY, 1, _GX * _GY % P)


def _compress(point):
    x, y, z, _ = point
    inverse = pow(z, -1, P)
    x, y = x * inverse % P, y * inverse % P
    return (y | ((x & 1) << 255)).to_bytes(32, "little")


def _decompress(data):
    value = int.from_bytes(data, "little")
    y = value & ((1 << 255) - 1)
    x = _recover_x(y, value >> 255)
    return None if x is None else (x, y, 1, x * y % P)


def _small_order(point):
    x, y, z, _ = _mul(8, point)
    return x % P == 0 and (y - z) % P == 0


def _expand(seed):
    h = hashlib.sha512(seed).digest()
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= 1 << 254
    return a, h[32:]


def secret_scalar(seed):
    return _expand(seed)[0]


def challenge(big_r, pub, message):
    return int.from_bytes(hashlib.sha512(big_r + pub + message).digest(), "little") % L


def multiple_plus(n, encoded=None):
    """The point n times the base point, plus another one when it is given, encoded."""
    point = _mul(n, G)
    return _compress(point if encoded is None else _add(point, _decompress(encoded)))


def point_of_order_8():
    """The first point of order 8 that is found going up; its three doublings give the neutral point."""
    for y in range(2, 100):
        point = _decompress(y.to_bytes(32, "little"))
        if point is None:
            continue
        point = _mul(L, point)
        x, y4, z, _ = _mul(4, point)
        if x % P or (y4 - z) % P:
            return _compress(point)
    raise ValueError("none")


def public_key(seed):
    return _compress(_mul(_expand(seed)[0], G))


def sign(seed, message):
    a, prefix = _expand(seed)
    pub = _compress(_mul(a, G))
    r = int.from_bytes(hashlib.sha512(prefix + message).digest(), "little") % L
    big_r = _compress(_mul(r, G))
    k = challenge(big_r, pub, message)
    return big_r + ((r + k * a) % L).to_bytes(32, "little")


def verify(pub, message, signature):
    """The verification of chapter 4.1: S below L, canonical points of no small order, equation without cofactor."""
    if len(pub) != 32 or len(signature) != 64:
        return False
    a = _decompress(pub)
    r = _decompress(signature[:32])
    s = int.from_bytes(signature[32:], "little")
    if a is None or r is None or s >= L or _small_order(a) or _small_order(r):
        return False
    k = challenge(signature[:32], pub, message)
    minus_a = (P - a[0], a[1], a[2], P - a[3])
    return _compress(_add(_mul(s, G), _mul(k, minus_a))) == signature[:32]
