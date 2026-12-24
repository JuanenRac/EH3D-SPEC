# EH3D-SPEC - tools/canonical.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
"""Canonical JSON (RFC 8785) and the hashes built on it."""
import hashlib
import json


def _number(value):
    if isinstance(value, int):
        if int(float(value)) != value:
            raise ValueError("integer not exact as a double")
        value = float(value)
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError("not a finite number")
    if value == 0:
        return "0"
    sign = "-" if value < 0 else ""
    text = repr(abs(value))
    mantissa, _, exponent = text.partition("e")
    whole, _, fraction = mantissa.partition(".")
    fraction = "" if fraction == "0" else fraction
    digits = (whole + fraction).lstrip("0")
    point = len(whole) + int(exponent or 0)
    point -= len(whole + fraction) - len((whole + fraction).lstrip("0"))
    digits = digits.rstrip("0") or "0"
    if len(digits) <= point <= 21:
        return sign + digits + "0" * (point - len(digits))
    if 0 < point <= 21:
        return sign + digits[:point] + "." + digits[point:]
    if -6 < point <= 0:
        return sign + "0." + "0" * -point + digits
    e = point - 1
    head = digits[0] + ("." + digits[1:] if len(digits) > 1 else "")
    return sign + head + "e" + ("+" if e >= 0 else "-") + str(abs(e))


def text(value):
    """The canonical JSON text of a value, without line feed."""
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, (int, float)):
        return _number(value)
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, list):
        return "[" + ",".join(text(item) for item in value) + "]"
    keys = sorted(value, key=lambda key: key.encode("utf-16-be"))
    return "{" + ",".join(text(key) + ":" + text(value[key]) for key in keys) + "}"


def data(value):
    """The bytes of a canonical record file."""
    return (text(value) + "\n").encode("utf-8")


def sha256(blob):
    return hashlib.sha256(blob).hexdigest()


def content_hash(files):
    """Hash of a set of files given as {name: bytes}."""
    rows = [[name, len(files[name]), sha256(files[name])] for name in sorted(files, key=lambda n: n.encode("utf-8"))]
    return sha256(text(rows).encode("utf-8"))


def signing_message(label, record):
    body = {key: value for key, value in record.items() if key != "signature"}
    return (label + "\n" + text(body)).encode("utf-8")
