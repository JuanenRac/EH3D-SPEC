# EH3D-SPEC - tools/branch_crypto.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
"""The branch encryption of chapter 4.2, written apart from any implementation (stdlib only).

Argon2id version 1.3 (RFC 9106) and XChaCha20-Poly1305. It is here to make and to check the
known answers of vectors/encryption.json: it is slow, not constant time and only for test
vectors, never for a real password.
"""
import hashlib
import re
import struct
import unicodedata

M32 = 0xFFFFFFFF
M64 = 0xFFFFFFFFFFFFFFFF


def _le32(value):
    return struct.pack("<I", value)


def _long_hash(data, length):
    data = _le32(length) + data
    if length <= 64:
        return hashlib.blake2b(data, digest_size=length).digest()
    turns = (length + 31) // 32 - 2
    value = hashlib.blake2b(data).digest()
    out = value[:32]
    for _ in range(turns - 1):
        value = hashlib.blake2b(value).digest()
        out += value[:32]
    return out + hashlib.blake2b(value, digest_size=length - 32 * turns).digest()


def _rotr(value, bits):
    return ((value >> bits) | (value << (64 - bits))) & M64


def _mix(v, a, b, c, d):
    v[a] = (v[a] + v[b] + 2 * (v[a] & M32) * (v[b] & M32)) & M64
    v[d] = _rotr(v[d] ^ v[a], 32)
    v[c] = (v[c] + v[d] + 2 * (v[c] & M32) * (v[d] & M32)) & M64
    v[b] = _rotr(v[b] ^ v[c], 24)
    v[a] = (v[a] + v[b] + 2 * (v[a] & M32) * (v[b] & M32)) & M64
    v[d] = _rotr(v[d] ^ v[a], 16)
    v[c] = (v[c] + v[d] + 2 * (v[c] & M32) * (v[d] & M32)) & M64
    v[b] = _rotr(v[b] ^ v[c], 63)


_ROUND = ((0, 4, 8, 12), (1, 5, 9, 13), (2, 6, 10, 14), (3, 7, 11, 15),
          (0, 5, 10, 15), (1, 6, 11, 12), (2, 7, 8, 13), (3, 4, 9, 14))
_ROWS = [list(range(16 * i, 16 * i + 16)) for i in range(8)]
_COLUMNS = [[2 * i + 16 * row + half for row in range(8) for half in (0, 1)] for i in range(8)]


def _compress(x, y):
    mixed = [a ^ b for a, b in zip(x, y)]
    work = list(mixed)
    for places in _ROWS + _COLUMNS:
        v = [work[i] for i in places]
        for a, b, c, d in _ROUND:
            _mix(v, a, b, c, d)
        for i, value in zip(places, v):
            work[i] = value
    return [a ^ b for a, b in zip(work, mixed)]


def argon2id(password, salt, memory_kib, passes, lanes, length=32, secret=b"", data=b""):
    """Argon2id version 0x13; memory_kib is at least 8 * lanes."""
    head = b"".join(_le32(v) for v in (lanes, length, memory_kib, passes, 0x13, 2))
    for part in (password, salt, secret, data):
        head += _le32(len(part)) + part
    h0 = hashlib.blake2b(head).digest()
    blocks = 4 * lanes * (memory_kib // (4 * lanes))
    width = blocks // lanes
    segment = width // 4
    memory = [[None] * width for _ in range(lanes)]
    for lane in range(lanes):
        for column in (0, 1):
            block = _long_hash(h0 + _le32(column) + _le32(lane), 1024)
            memory[lane][column] = list(struct.unpack("<128Q", block))
    zero = [0] * 128
    for turn in range(passes):
        for part in range(4):
            for lane in range(lanes):
                independent = turn == 0 and part < 2
                addresses, counter = [], 0
                for index in range(segment):
                    column = part * segment + index
                    if independent and index % 128 == 0:
                        counter += 1
                        block = [turn, lane, part, blocks, passes, 2, counter] + [0] * 121
                        addresses = _compress(zero, _compress(zero, block))
                    if turn == 0 and column < 2:
                        continue
                    previous = memory[lane][(column - 1) % width]
                    random = addresses[index % 128] if independent else previous[0]
                    other = lane if turn == 0 and part == 0 else (random >> 32) % lanes
                    done = part * segment if turn == 0 else width - segment
                    if other == lane:
                        area = done + index - 1
                    else:
                        area = done - (1 if index == 0 else 0)
                    low = random & M32
                    back = area - 1 - ((area * ((low * low) >> 32)) >> 32)
                    start = 0 if turn == 0 else ((part + 1) * segment) % width
                    block = _compress(previous, memory[other][(start + back) % width])
                    if turn:
                        block = [a ^ b for a, b in zip(block, memory[lane][column])]
                    memory[lane][column] = block
    final = [0] * 128
    for lane in range(lanes):
        final = [a ^ b for a, b in zip(final, memory[lane][width - 1])]
    return _long_hash(struct.pack("<128Q", *final), length)


def _rotl(value, bits):
    return ((value << bits) | (value >> (32 - bits))) & M32


def _rounds(state):
    x = list(state)
    for _ in range(10):
        for a, b, c, d in _ROUND:
            x[a] = (x[a] + x[b]) & M32
            x[d] = _rotl(x[d] ^ x[a], 16)
            x[c] = (x[c] + x[d]) & M32
            x[b] = _rotl(x[b] ^ x[c], 12)
            x[a] = (x[a] + x[b]) & M32
            x[d] = _rotl(x[d] ^ x[a], 8)
            x[c] = (x[c] + x[d]) & M32
            x[b] = _rotl(x[b] ^ x[c], 7)
    return x


_SIGMA = struct.unpack("<4I", b"expand 32-byte k")


def _keystream(key, nonce, counter, length):
    out = bytearray()
    while len(out) < length:
        state = list(_SIGMA) + list(struct.unpack("<8I", key)) + [counter] + list(struct.unpack("<3I", nonce))
        out += struct.pack("<16I", *((a + b) & M32 for a, b in zip(_rounds(state), state)))
        counter += 1
    return bytes(out[:length])


def _poly1305(key, message):
    r = int.from_bytes(key[:16], "little") & 0x0FFFFFFC0FFFFFFC0FFFFFFC0FFFFFFF
    s = int.from_bytes(key[16:32], "little")
    total = 0
    for at in range(0, len(message), 16):
        total = (total + int.from_bytes(message[at:at + 16] + b"\x01", "little")) * r % ((1 << 130) - 5)
    return ((total + s) & ((1 << 128) - 1)).to_bytes(16, "little")


def xchacha20_poly1305(key, nonce, plain, associated):
    """Return the ciphertext followed by the 16 byte tag (the nonce is 24 bytes)."""
    state = list(_SIGMA) + list(struct.unpack("<8I", key)) + list(struct.unpack("<4I", nonce[:16]))
    x = _rounds(state)
    subkey = struct.pack("<8I", *(x[:4] + x[12:]))
    short = bytes(4) + nonce[16:]
    cipher = bytes(a ^ b for a, b in zip(plain, _keystream(subkey, short, 1, len(plain))))

    def padded(part):
        return part + bytes(-len(part) % 16)

    message = padded(associated) + padded(cipher) + struct.pack("<2Q", len(associated), len(cipher))
    return cipher + _poly1305(_keystream(subkey, short, 0, 32), message)


def associated_data(branch, name):
    """The associated data of one file of an encrypted branch."""
    parts = ("eh3d-branch-encryption-v1", "xchacha20-poly1305", branch, name)
    return b"\0".join(part.encode("utf-8") for part in parts)


def parameters(encryption):
    """(salt, memory, passes, lanes) of the record of an encrypted branch.

    ValueError when it is not one of this version, before anything is derived (chapter 4.2).
    """
    if encryption.get("algorithm") != "xchacha20-poly1305":
        raise ValueError("unknown algorithm")
    given = encryption.get("parameters")
    if not isinstance(given, dict) or given.get("kdf") != "argon2id-v19":
        raise ValueError("unknown key derivation")
    memory, passes, lanes = cost = [given.get(key) for key in ("m", "t", "p")]
    if any(type(value) is not int for value in cost):
        raise ValueError("a cost that is not an integer")
    if not (1 <= passes <= 16 and 1 <= lanes <= 16 and 8 * lanes <= memory <= 1024 * 1024
            and memory * passes <= 4 * 1024 * 1024):
        raise ValueError("a cost out of range")
    salt = given.get("salt")
    if not isinstance(salt, str) or not re.fullmatch("[0-9a-f]{32}", salt):
        raise ValueError("the salt is not 32 hexadecimal digits")
    return bytes.fromhex(salt), memory, passes, lanes


def is_stored_file(stored):
    """True when the bytes have the shape of an encrypted file: the version, a nonce and a tag."""
    return len(stored) >= 41 and stored[0] == 1


def open_file(key, branch, name, stored):
    """The clear bytes of one stored file, or None when the key or the file is wrong."""
    if not is_stored_file(stored):
        return None
    nonce, cipher = stored[1:25], stored[25:-16]
    plain = xchacha20_poly1305(key, nonce, cipher, associated_data(branch, name))[:len(cipher)]
    return plain if seal(key, branch, name, plain, nonce) == stored else None


def open_with_password(password, salt, memory_kib, passes, lanes, branch, name, stored):
    """The reading order of chapter 4.2: the password as typed and, then, its NFC form."""
    normal = unicodedata.normalize("NFC", password)
    for attempt in [password] + ([normal] if normal != password else []):
        key = argon2id(attempt.encode("utf-8"), salt, memory_kib, passes, lanes)
        plain = open_file(key, branch, name, stored)
        if plain is not None:
            return plain
    return None


def seal(key, branch, name, plain, nonce):
    """The stored bytes of one file: version 01, nonce, ciphertext and tag."""
    return b"\x01" + nonce + xchacha20_poly1305(key, nonce, plain, associated_data(branch, name))
