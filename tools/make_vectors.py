# EH3D-SPEC - tools/make_vectors.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
"""Writes the conformance vectors in vectors/. All content is synthetic.

The output is the same bytes on every computer: the entries use uncompressed
deflate blocks, fixed times and a fixed, public test key.
"""
import itertools
import json
import os
import shutil
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import branch_crypto
import canonical
import ed25519
import validate

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "vectors")
# A test key that is public on purpose. It protects nothing.
SEED = bytes(range(32))
PUBLIC = ed25519.public_key(SEED)
KEY_ID = "ed25519:" + canonical.sha256(PUBLIC)[:32]
ZERO = "0" * 64


def deflate_stored(data):
    out, blocks = bytearray(), [data[i:i + 65535] for i in range(0, len(data), 65535)] or [b""]
    for number, block in enumerate(blocks):
        out.append(1 if number == len(blocks) - 1 else 0)
        out += struct.pack("<2H", len(block), len(block) ^ 0xFFFF) + block
    return bytes(out)


def zip_bytes(entries, change=None, count=None, tail=b""):
    """entries: [(name, data)]; change: {name: {field: value}} to break one."""
    body, directory = bytearray(), bytearray()
    for name, data in entries:
        raw = name.encode("utf-8")
        item = {"flags": 0 if raw.isascii() else 0x0800, "method": 8, "crc": zlib.crc32(data),
                "size": len(data), "external": 0o100644 << 16, "extra": b"", "packed": None}
        item.update((change or {}).get(name, {}))
        packed = item["packed"] if item["packed"] is not None else (deflate_stored(data) if item["method"] == 8 else data)
        common = struct.pack("<5H3I", 20, item["flags"], item["method"], 0, 0x0021, item["crc"], len(packed), item["size"])
        own = dict(item, packed_size=len(packed))
        own.update(item.get("local", {}))
        header = struct.pack("<5H3I", 20, own["flags"], own["method"], 0, 0x0021, own["crc"], own["packed_size"],
                             own["size"])
        offset = len(body)
        local, spare = item.get("local_name", raw), item.get("local_extra", b"")
        body += b"PK\x03\x04" + header + struct.pack("<2H", len(local), len(spare)) + local + spare + packed
        body += item.get("descriptor", b"")
        directory += b"PK\x01\x02" + struct.pack("<H", 0x0314) + common
        directory += struct.pack("<5H2I", len(raw), len(item["extra"]), 0, 0, 0, item["external"], offset)
        directory += raw + item["extra"]
    total = len(entries) if count is None else count
    end = b"PK\x05\x06" + struct.pack("<4H2IH", 0, 0, total, total, len(directory), len(body), 0)
    return bytes(body + directory) + end + tail


def js(value):
    return canonical.data(value)


def pretty(value):
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def project(branches=None, record=None, index=None, extra=None, sign=(), sign_project=False,
            after_sign=None, drop_index=(), bind_records=False):
    """Build the entries of a project.

    branches: {id: {"files": {}, "record": {}, "depends": [(source, artifact, uses)], "no_record": bool}}
    """
    branches = branches or {}
    hashes = {b: canonical.content_hash(spec["files"]) for b, spec in branches.items()}
    files, listing = {}, []
    for branch, spec in branches.items():
        for name, data in spec["files"].items():
            files["%s/%s" % (branch, name)] = data
        if branch.startswith("x-"):
            continue
        app = branch.split("/")[-1]
        body = {"schema": 1, "branch": branch, "app": app, "format": "1.0", "app_version": "0.1.0",
                "content_hash": hashes[branch]}
        depends = [{"branch": s, "hash": hashes.get(s, ZERO), "format": "1.0", "artifact": a,
                    "artifact_version": 1, "uses": u} for s, a, u in spec.get("depends", [])]
        if depends:
            body["depends"] = depends
        body.update(spec.get("record", {}))
        if branch in sign:
            signature = ed25519.sign(SEED, canonical.signing_message("eh3d-branch-signature-v1", body))
            body["signature"] = {"algorithm": "ed25519", "key_id": KEY_ID, "value": signature.hex()}
        if after_sign and branch in after_sign:
            body.update(after_sign[branch])
        if not spec.get("no_record"):
            files[branch + "/branch.json"] = js(body)
        if branch not in drop_index:
            listing.append({"id": branch, "app": body["app"], "format": body["format"],
                            "app_version": body["app_version"], "content_hash": hashes[branch]})
            if bind_records:
                listing[-1]["record_hash"] = canonical.sha256(files[branch + "/branch.json"])
    head = {"schema": 1, "format_version": "1.0.0", "container_version": "1.0",
            "id": "00dc6acf-ac00-7000-8000-000000000001", "name": "Synthetic test project",
            "units": "millimetres", "created": "2000-01-01T00:00:00Z", "modified": "2000-01-01T00:00:00Z",
            "branches": sorted(listing, key=lambda i: i["id"])}
    head.update(index or {})
    head.update(record or {})
    if sign_project:
        signature = ed25519.sign(SEED, canonical.signing_message("eh3d-project-signature-v1", head))
        head["signature"] = {"algorithm": "ed25519", "key_id": KEY_ID, "value": signature.hex()}
    files.update(extra or {})
    files["project.json"] = js(head)
    return files


def seal_entries(files, skip_listing=(), wrong=()):
    listed = {n: {"sha256": ZERO if n in wrong else canonical.sha256(d), "size": len(d)}
              for n, d in files.items() if n not in skip_listing}
    order = sorted((n for n in files if n != "project.json"), key=lambda n: n.encode("utf-8"))
    order += [n for n in ("project.json",) if n in files]
    return [(n, files[n]) for n in order] + [("integrity.json", js({"algorithm": "sha256", "files": listed}))]


def build(files, **zip_options):
    return zip_bytes(seal_entries(files), **zip_options)


def outline():
    return {"artifact": "outline2d", "version": 1, "units": "nm", "thickness": 1600000,
            "outline": [[0, 0], [40000000, 0], [40000000, 30000000], [0, 30000000]]}


def board():
    return {"name": "synthetic", "outline": [{"x_nm": 0, "y_nm": 0}, {"x_nm": 40000000, "y_nm": 0},
                                              {"x_nm": 40000000, "y_nm": 30000000}],
            "layers": {}, "nets": {}, "footprints": {}, "components": {}, "pad_nets": [], "tracks": {},
            "vias": {}, "zones": {}}


def job():
    return {"format_version": "1.0.0", "id": "00dc6acf-ac00-7000-8000-000000000002", "name": "job",
            "created": "2000-01-01T00:00:00Z", "modified": "2000-01-01T00:00:00Z", "units": "millimetres",
            "zero_piece": None, "layers": [{"path": "layers/top.gbr", "kind": "copper", "name": "top.gbr"}],
            "tools": [], "toolpaths": [], "fiducials": [], "notes": None}


def pcb_branch():
    return {"files": {"board.json": js(board()), "outline2d.json": js(outline())}}


def cad_branch():
    return {"files": {"board/outline2d.json": js(outline()),
                      "mounts2d.json": js({"artifact": "mounts2d", "version": 1, "units": "nm", "mounts": []})},
            "depends": [("pcb", "outline2d", ["board/outline2d.json"])]}


def two():
    return {"pcb": pcb_branch(), "cad": cad_branch()}


def docs_branches():
    meta = {"schema": 1, "title": {"en": "Synthetic", "es": "Sintetico"}, "authors": [{"name": "Test"}],
            "license": "CC-BY-4.0", "links": [{"title": {"en": "site"}, "url": "https://example.com/"}]}
    index = {"schema": 1, "documents": [
        {"path": "guide.en.md", "kind": "markdown", "title": {"en": "Guide"}, "lang": "en"},
        {"path": "guide.es.md", "kind": "markdown", "title": {"en": "Guide", "es": "Guia"}, "lang": "es",
         "translation_of": "guide.en.md"}]}
    return {"common": {"files": {"meta/meta.json": pretty(meta)}},
            "docs/project": {"files": {"index.json": js(index), "guide.en.md": b"# Guide\n",
                                       "guide.es.md": b"# Guia\n"}}}


def attachment_branch():
    content = b"synthetic attachment\n"
    digest = canonical.sha256(content)
    index = {"schema": 1, "attachments": [
        {"sha256": digest, "name": "note.txt", "size": len(content), "kind": "text", "storage": "inside",
         "components": [{"reference": "R1"}]},
        {"sha256": canonical.sha256(b"synthetic datasheet\n"), "name": "datasheet.pdf", "kind": "pdf",
         "storage": "link", "url": "https://example.com/datasheet.pdf"}]}
    return {"attachments": {"files": {"index.json": pretty(index), "blobs/%s/00000" % digest: content}}}


def origin_branch(size_error=0):
    original = b"synthetic original\n"
    report = {"schema": 1, "source": {"format": "example", "name": "board.example",
                                      "sha256": canonical.sha256(original), "size": len(original) + size_error},
              "converter": {"name": "make-vectors", "version": "1.0"}, "original": "origin/board.example",
              "read": [{"item": "parts", "count": 0}], "not_read": [], "export_losses": []}
    return {"pcb": {"files": {"board.json": js(board()), "origin/board.example": original,
                              "origin/report.json": js(report)}}}


def docs_of(documents, names):
    files = {name: b"x\n" for name in names}
    files["index.json"] = js({"schema": 1, "documents": documents})
    return build(project({"docs/project": {"files": files}}))


def attachment_index(**changes):
    branch = attachment_branch()
    index = json.loads(branch["attachments"]["files"]["index.json"])
    index.pop("schema")
    index.update(changes.pop("index", {}))
    index["attachments"][0].update(changes)
    branch["attachments"]["files"]["index.json"] = pretty(index)
    return build(project(branch))


def signed_newer_members():
    """Members of a later minor inside seal, encryption and signature, all signatures still valid."""
    seal = {"by": "test", "at": "2000-01-01", "later": 1}
    encryption = {"algorithm": "xchacha20-poly1305", "key_id": "test", "later": 2,
                  "parameters": {"kdf": "argon2id-v19", "m": 65536, "t": 3, "p": 1, "salt": "0" * 32}}
    files = project({"cad": {"files": {"a.bin": b"\x01" + bytes(56)},
                             "record": {"seal": seal, "encryption": encryption}}},
                    record={"seal": seal}, sign=("cad",), sign_project=True)
    for name in ("cad/branch.json", "project.json"):
        record = json.loads(files[name])
        record["signature"]["later"] = 3
        files[name] = js(record)
    return build(files)


def other_algorithm():
    signature = {"algorithm": "later-algorithm", "key_id": KEY_ID, "value": "later"}
    return build(project({"cnc": {"files": {"a.txt": b"a\n"}, "record": {"signature": signature}}}))


# A password that is public on purpose, with a letter outside ASCII. Costs far below what a writer uses.
PASSWORD = "public test password \u00f1"
ENCRYPTED = (("cad", "project.phoenixproj", b"synthetic design\n", 64, 3, 1),
             ("cad", "board/notes.txt", b"", 64, 3, 1),
             ("docs/cad", "guide.en.md", b"# A synthetic guide longer than one block of the cipher, " * 3, 128, 1, 2))


def encryption_cases():
    """The known answers of chapter 4.2: each file with its salt, cost, nonce and stored bytes."""
    cases = []
    for number, (branch, name, plain, memory, passes, lanes) in enumerate(ENCRYPTED):
        salt = bytes([0x10 + (branch == "docs/cad")] * 16)
        nonce = bytes(range(number * 24, number * 24 + 24))
        key = branch_crypto.argon2id(PASSWORD.encode("utf-8"), salt, memory, passes, lanes)
        cases.append({"branch": branch, "name": name, "password": PASSWORD, "salt": salt.hex(), "m": memory,
                      "t": passes, "p": lanes, "key": key.hex(), "nonce": nonce.hex(),
                      "associated_data": branch_crypto.associated_data(branch, name).hex(), "plain": plain.hex(),
                      "stored": branch_crypto.seal(key, branch, name, plain, nonce).hex()})
    return cases


def encrypted_project():
    """A file with the encrypted branches of the known answers, which the password opens."""
    branches = {}
    for case in encryption_cases():
        record = {"algorithm": "xchacha20-poly1305", "key_id": "test",
                  "parameters": {"kdf": "argon2id-v19", "m": case["m"], "t": case["t"], "p": case["p"],
                                 "salt": case["salt"]}}
        spec = branches.setdefault(case["branch"], {"files": {}, "record": {"encryption": record}})
        spec["files"][case["name"]] = bytes.fromhex(case["stored"])
    return build(project(branches))


def two_directories(shown, hidden):
    """An archive whose comment holds a second central directory and end record, for other entries.

    The archive ends with the first end record, whose comment reaches the end of the file; the
    second one stops a byte short of it. Only the first set of entries is the file.
    """
    def parts(entries, base):
        blob = zip_bytes(entries)
        size, start = struct.unpack("<2I", blob[-10:-2])
        directory = bytearray(blob[start:start + size])
        at = 0
        while at < size:
            name, extra, comment = struct.unpack("<3H", directory[at + 28:at + 34])
            local = struct.unpack("<I", directory[at + 42:at + 46])[0]
            directory[at + 42:at + 46] = struct.pack("<I", local + base)
            at += 46 + name + extra + comment
        return blob[:start], bytes(directory)

    def end(count, size, start, comment):
        return b"PK\x05\x06" + struct.pack("<4H2IH", 0, 0, count, count, size, start, comment)

    first, directory = parts(shown, 0)
    second, other = parts(hidden, len(first))
    start = len(first) + len(second)
    comment = other + end(len(hidden), len(other), start + len(directory) + 22, 0) + b"x"
    return first + second + directory + end(len(shown), len(directory), start, len(comment)) + comment


def patched(blob, at, data):
    """The archive with other bytes at a place of its end record (negative offsets count from the end)."""
    out = bytearray(blob)
    out[at:at + len(data) or None] = data
    return bytes(out)


HEAD_ID = "00dc6acf-ac00-7000-8000-000000000001"


def inventory():
    return pretty({"bomFormat": "CycloneDX", "specVersion": "1.6", "version": 1, "components": [
        {"type": "library", "name": "synthetic-rtos", "version": "1.0", "licenses": [{"license": {"id": "MIT"}}]}]})


def firmware_branch(content=b"synthetic firmware image\n", **image_changes):
    image = {"id": "app", "file": "images/mcu/app.bin", "kind": "bin", "address": 65536, "version": "1.0.0",
             "size": len(content), "sha256": canonical.sha256(content), "reproducible": True,
             "source": {"branch_hash": "1" * 64, "toolchain": [{"name": "esp-idf", "version": "5.4"}]}}
    image.update(image_changes)
    steps = [{"kind": "erase"}, {"kind": "write", "image": "app"}, {"kind": "verify", "image": "app"},
             {"kind": "fuse", "name": "synthetic-fuse", "value": "1", "irreversible": True},
             {"kind": "provision", "name": "node-key"}, {"kind": "reset"}]
    target = {"id": "mcu", "component": {"reference": "U1", "chip": "ESP32-S3"}, "interface": "usb-serial",
              "images": [image], "steps": steps}
    return {"files": {"firmware.json": pretty({"schema": 1, "targets": [target]}), "images/mcu/app.bin": content,
                      "inventory.cdx.json": inventory()}}


def firmware_with(change):
    branch = firmware_branch()
    record = json.loads(branch["files"]["firmware.json"])
    change(record["targets"][0])
    branch["files"]["firmware.json"] = pretty(record)
    return build(project({"firmware": branch}))


def code_branch():
    record = {"schema": 1, "projects": [{"id": "node", "name": "Synthetic node", "components": ["U1"],
              "revision": {"vcs": "git", "commit": "0" * 40, "dirty": False},
              "build": {"toolchain": [{"name": "esp-idf", "version": "5.4"}], "command": "idf.py build"}}]}
    return {"files": {"code.json": pretty(record), "src/node/main.c": b"int main(void) { return 0; }\n",
                      "inventory.cdx.json": inventory()}}


def assembly_branch(used="screw"):
    record = {"schema": 1, "parts": [{"id": "screw", "name": "M3x8", "quantity": 4}],
              "steps": [{"id": "close", "title": {"en": "Close the box"}, "parts": [{"id": used, "quantity": 4}],
                         "media": ["media/close.svg"], "torque_nm": 0.5}]}
    return {"files": {"assembly.json": pretty(record), "media/close.svg": b"<svg/>\n"}}


def test_branch(low=3.2, high=3.4):
    record = {"schema": 1, "plan": {"id": "node-test", "version": 1}, "instruments": [{"id": "dmm", "name": "DMM"}],
              "steps": [{"id": "rail", "title": {"en": "3V3 rail"}, "kind": "measure", "instrument": "dmm",
                         "unit": "V", "min": low, "max": high}]}
    return {"files": {"test.json": pretty(record)}}


def production_branch(operator="OP-07", serials=("SN1", "SN2"), project_id=HEAD_ID, sign=True, after=None,
                      note=None):
    lot = {"schema": 1, "lot": "lot-1", "project_id": project_id, "quantity": len(serials), "prototype": True}
    units = b"".join(js({"serial": serial, "result": "pass", "operator": operator, "station": "ST-1",
                         "test": {"plan": "node-test", "version": 1,
                                  "steps": [{"id": "rail", "pass": True, "value": 3.3}]}}) for serial in serials)
    files = {"lot.json": pretty(lot), "units.jsonl": units,
             "issues.jsonl": js(dict({"code": "solder", "serial": serials[0], "action": "repair"},
                                     **({} if note is None else {"note": note})))}
    if sign:
        rows = [[name, len(files[name]), canonical.sha256(files[name])] for name in sorted(files)]
        message = canonical.signing_message("eh3d-lot-signature-v1",
                                            {"files": rows, "lot": "lot-1", "project_id": project_id})
        files["signature.json"] = js({"algorithm": "ed25519", "key_id": KEY_ID,
                                      "value": ed25519.sign(SEED, message).hex()})
    files.update(after or {})
    return {"files": {"lots/lot-1/" + name: data for name, data in files.items()}}


def product_branch(label="labels/box.svg"):
    record = {"schema": 1, "variants": [{"id": "base", "name": {"en": "Base"}}],
              "labels": [{"id": "box", "file": label, "variant": "base"}],
              "manuals": [{"lang": "en", "url": "https://example.com/manual"}]}
    return {"files": {"product.json": pretty(record), "labels/box.svg": b"<svg/>\n"}}


def release_branch(profile, included, marked=None):
    listing = [{"id": name, "format": "1.0", "content_hash": "1" * 64, "included": name in included}
               for name in ("code", "firmware", "production")]
    record = {"schema": 1, "id": "00dc6acf-ac00-7000-8000-000000000003", "profile": profile,
              "project_id": HEAD_ID, "source": {"content_hash": "2" * 64, "branches": listing}}
    if marked is not None:
        record["marked"] = marked
    return {"files": {"release.json": pretty(record)}}


def fabrication_vectors(ok, finding):
    def one(branch, content, **options):
        return build(project({branch: content}, **options))

    def bad(name, description, branch, blob, number=15, **options):
        return finding(name, description, blob, [(number, branch)], **options)

    yield ok("code-and-firmware", "Sources and images in two branches, with their inventories",
             build(project({"code": code_branch(), "firmware": firmware_branch()})))
    yield ok("assembly", "A step of assembly with its part and picture", one("assembly", assembly_branch()))
    yield ok("test-plan", "A test plan", one("test", test_branch()))
    yield ok("production-lot", "A signed lot with units and an issue", one("production", production_branch()),
             pubkey=True)
    yield ok("product", "A finished product", one("product", product_branch()))
    yield ok("factory-package", "Images without sources, signed, with release.json", build(project(
        {"common": release_branch("ems", ("firmware",)), "firmware": firmware_branch()}, sign=("firmware",),
        sign_project=True)), pubkey=True, require_project=True)
    yield ok("return-package", "What a factory returns", build(project(
        {"common": release_branch("return", ("production",)), "production": production_branch()})), pubkey=True)
    yield bad("firmware-image-differs", "An image with another hash than announced", "firmware",
              one("firmware", firmware_branch(sha256="0" * 64)))
    yield bad("firmware-step-unknown-image", "A step that writes an image that is not there", "firmware",
              firmware_with(lambda target: target["steps"][1].update(image="other")))
    yield bad("firmware-provision-with-value", "A provisioning step that holds a value", "firmware",
              firmware_with(lambda target: target["steps"][4].update(value="not-allowed")))
    yield bad("assembly-unknown-part", "A step that uses a part that is not listed", "assembly",
              one("assembly", assembly_branch(used="nut")))
    yield bad("test-limits-crossed", "A lower limit above the upper one", "test", one("test", test_branch(3.4, 3.2)))
    yield bad("production-operator-name", "An operator written as a name", "production",
              one("production", production_branch(operator="Jane Example")))
    yield bad("production-duplicate-serial", "A serial twice in a lot", "production",
              one("production", production_branch(serials=("SN1", "SN1"))))
    yield bad("production-other-project", "A lot of another project", "production",
              one("production", production_branch(project_id="other", sign=False)))
    yield bad("production-lot-signature-broken", "A lot changed after it was signed", "production",
              one("production", production_branch(after={"issues.jsonl": js({"code": "other"})})), 21, pubkey=True)
    yield bad("product-missing-file", "A label whose file is not there", "product",
              one("product", product_branch(label="labels/none.svg")))
    yield bad("release-branch-absent", "release.json says a branch is included that is not there", "common",
              one("common", release_branch("ems", ("firmware",))))


def elf(*sections):
    """A 32 bit ELF file that holds only the named sections: [(name, type)]."""
    listed = list(sections) + [(".shstrtab", 3)]
    names, offsets = b"\0", []
    for name, _ in listed:
        offsets.append(len(names))
        names += name.encode("ascii") + b"\0"
    headers = bytes(40)
    for number, (name, kind) in enumerate(listed):
        length = len(names) if name == ".shstrtab" else 0
        headers += struct.pack("<10I", offsets[number], kind, 0, 0, 52, length, 0, 0, 0, 0)
    head = b"\x7fELF\x01\x01\x01" + bytes(9) + struct.pack(
        "<2H5I6H", 2, 94, 1, 0, 0, 52 + len(names), 0, 52, 0, 0, 40, len(listed) + 1, len(listed))
    return head + names + headers


def export_vectors(ok, finding):
    """The rules of chapter 10 that a file can show: sources that leave, ELF images and notes."""
    def package(branches, profile="ems", marked=None):
        common = release_branch(profile, (), marked)
        return build(project(dict({"common": common}, **branches)))

    def image(*sections):
        branch = firmware_branch(content=elf(*sections), kind="elf", file="images/mcu/app.elf")
        files = branch["files"]
        files["images/mcu/app.elf"] = files.pop("images/mcu/app.bin")
        return branch

    text = (".text", 1)
    yield ok("package-elf-stripped", "A package with an ELF image without symbols",
             package({"firmware": image(text)}))
    yield ok("elf-symbols-outside-package", "The project itself may hold an ELF image with symbols",
             build(project({"firmware": image(text, (".symtab", 2), (".debug_info", 1))})))
    yield finding("package-elf-symbols", "A package with a symbol table in an ELF image",
                  package({"firmware": image(text, (".symtab", 2))}), [(15, "firmware")])
    yield finding("package-elf-debug", "A package with debug sections in an ELF image",
                  package({"firmware": image(text, (".debug_line", 1))}), [(15, "firmware")])

    sources = {"code": code_branch, "cad": lambda: {"files": {"project.phoenixproj": b"synthetic design\n"}},
               "origin": lambda: origin_branch()["pcb"]}
    names = {"code": "code", "cad": "cad", "origin": "pcb"}
    every = {names[word]: make() for word, make in sources.items()}
    yield ok("package-sources-marked", "Sources in a package, each marked by hand",
             package(every, marked=["cad", "code", "origin"]))
    yield ok("package-developer-sources", "The developer profile holds the sources", package(every, "developer"))
    for word, make in sources.items():
        yield finding("package-%s-not-marked" % word, "A package with %s that nobody marked" % word,
                      package({names[word]: make()}), [(15, "common")])

    for name, length in (("production-note-short", 1000), ("production-note-long", 1001)):
        blob = build(project({"production": production_branch(sign=False, note="\u00f1" * length)}))
        if length <= 1000:
            yield ok(name, "A note of 1000 characters", blob)
        else:
            yield finding(name, "A note of 1001 characters", blob, [(15, "production")])


def strict_vectors(ok, refused, finding):
    """The stricter reading of chapter 1.4 and what signatures cover since 1.1 (chapter 4.6)."""
    good = seal_entries(project())
    data = dict(good)["project.json"]
    crc, packed = zlib.crc32(data), len(deflate_stored(data))
    fields = struct.pack("<3I", crc, packed, len(data))

    def header(**changes):
        return zip_bytes(good, change={"project.json": changes})

    for name, what, local in (("local-header-method", "method", {"method": 0}),
                              ("local-header-flags", "flags", {"flags": 0x0800}),
                              ("local-header-crc", "CRC", {"crc": 1}),
                              ("local-header-size", "size", {"size": 1}),
                              ("local-header-compressed-size", "compressed size", {"packed_size": 1})):
        yield refused(name, "The local header states another " + what, header(local=local), 7)
    zero = {"crc": 0, "size": 0, "packed_size": 0}
    yield ok("data-descriptor", "Zeros in the local header and the values in a data descriptor",
             header(flags=8, local=zero, descriptor=b"PK\x07\x08" + fields))
    yield ok("data-descriptor-without-signature", "A data descriptor without its optional signature",
             header(flags=8, local=zero, descriptor=fields))
    yield refused("data-descriptor-wrong", "The data descriptor states another CRC",
                  header(flags=8, local=zero, descriptor=struct.pack("<3I", crc ^ 1, packed, len(data))), 7)
    yield refused("local-zero-without-descriptor", "Zeros in the local header without bit 3", header(local=zero), 7)

    # the content of x-a/outer is the whole local record of x-a/inner
    inner = b"inside\n"
    held = zip_bytes([("x-a/inner", inner)])
    held = held[:held.index(b"PK\x01\x02")]
    files = project(extra={"x-a/outer": held, "x-a/inner": inner})
    entries = seal_entries(files)
    yield ok("entry-holding-a-record", "An entry whose content looks like a local record", zip_bytes(entries))
    blob = bytearray(zip_bytes(entries))
    start = blob.rindex(held)
    central = blob.index(b"x-a/inner", blob.index(b"PK\x01\x02")) - 4
    blob[central:central + 4] = struct.pack("<I", start)
    yield refused("entries-overlap", "The record of an entry lies inside another one", bytes(blob), 7)

    one = {"cnc": {"files": {"a.txt": b"a\n"}}}

    def with_text(entry, extra):
        files = project(one)
        files[entry] = files[entry].replace(b"{", b"{" + extra + b",", 1)
        return build(files)

    def deep(levels):
        return b'"later":' + b"[" * (levels - 1) + b"]" * (levels - 1)

    yield refused("duplicate-key-project", "A member twice in project.json",
                  with_text("project.json", b'"units":"inches"'), 15)
    entries = seal_entries(project(one))
    entries[-1] = ("integrity.json", entries[-1][1].replace(b"{", b'{"algorithm":"sha256",', 1))
    yield refused("duplicate-key-integrity", "A member twice in integrity.json", zip_bytes(entries), 10)
    for name, description, extra in (
            ("duplicate-key-branch", "A member twice in branch.json", b'"later":1,"later":2'),
            ("surrogate-half", "Half of a surrogate pair", b'"later":"\\ud800"'),
            ("number-too-large", "A number above the range of a double", b'"later":1e999'),
            ("integer-too-large", "An integer above the range of a double", b'"later":1' + b"0" * 400),
            ("nesting-129", "A record of 129 levels", deep(129))):
        yield finding(name, description, with_text("cnc/branch.json", extra), [(15, "cnc")])
    for name, description, extra in (
            ("same-key-in-two-objects", "The same member name in two objects", b'"later":{"later":1}'),
            ("surrogate-pair", "A whole surrogate pair", b'"later":"\\ud83d\\ude00"'),
            ("largest-number", "A number near the largest double", b'"later":1e308'),
            ("nesting-128", "A record of 128 levels", deep(128))):
        yield ok(name, description, with_text("cnc/branch.json", extra))

    def named(identifier):
        return build(project({"cnc": {"files": {"a.txt": b"a\n"}, "record": {"project_id": identifier}}},
                             sign=("cnc",)))

    yield ok("signed-branch-names-project", "A signed branch that names its project", named(HEAD_ID), pubkey=True,
             require_signed=["cnc"])
    yield finding("signed-branch-other-project", "A signed branch of another project", named("other"),
                  [(21, "cnc")], pubkey=True)

    def bound(sign=True, change=False):
        files = project(one, sign_project=sign, bind_records=True)
        if change:
            record = json.loads(files["cnc/branch.json"])
            record["seal"] = {"by": "somebody else", "at": "2000-01-02"}
            files["cnc/branch.json"] = js(record)
        return build(files)

    yield ok("record-hash-signed", "A project signature that covers branch.json", bound(), pubkey=True,
             require_project=True)
    yield finding("record-hash-changed", "branch.json changed under a project signature", bound(change=True),
                  [(21, None)], pubkey=True)
    yield ok("record-hash-unsigned", "record_hash is not judged without a signature", bound(False, True))


# (name, password of the writer, password the person types, whether the branch opens)
NFC = "public test password \u00f1"
NFD = "public test password n\u0303"
PASSWORDS = (("typed-decomposed", NFC, NFD, True), ("same-as-typed-before-1.1", NFD, NFD, True),
             ("composed-for-an-old-decomposed", NFD, NFC, False), ("wrong-password", NFC, NFC + "x", False))


def password_cases():
    """The reading order of chapter 4.2 for a password, with the answer of each case."""
    cases = []
    for number, (name, written, typed, opens) in enumerate(PASSWORDS):
        salt, nonce, plain = bytes([0x20 + number] * 16), bytes(range(number, number + 24)), b"synthetic\n"
        key = branch_crypto.argon2id(written.encode("utf-8"), salt, 64, 1, 1)
        case = {"name": name, "written": written, "typed": typed, "salt": salt.hex(), "m": 64, "t": 1, "p": 1,
                "branch": "cad", "file": "a.txt", "plain": plain.hex(),
                "stored": branch_crypto.seal(key, "cad", "a.txt", plain, nonce).hex(), "opens": opens}
        if not opens:
            case["code"] = "EH3D-PKG-023"
        cases.append(case)
    # the right password over files that nothing opens
    stored = bytes.fromhex(cases[1]["stored"])
    for name, changed in (("file-too-short", stored[:40]), ("file-of-another-version", b"\x02" + stored[1:])):
        cases.append(dict(cases[1], name=name, stored=changed.hex(), opens=False, code="EH3D-PKG-023"))
    return cases


def altered_signature(kind, message, public=None):
    """A signature that verifiers judge differently (chapter 4.1); only a strict one gives the same answer always."""
    public = public or PUBLIC
    secret = ed25519.secret_scalar(SEED)
    # any number does for r: the vectors have to be the same bytes every time
    r = int.from_bytes(bytes(range(32)), "little") % ed25519.L
    if kind == "s-not-reduced":
        good = ed25519.sign(SEED, message)
        return good[:32] + (int.from_bytes(good[32:], "little") + ed25519.L).to_bytes(32, "little")
    if kind == "r-small-order":
        point, r = NEUTRAL, 0
    elif kind == "r-not-canonical":
        point, r = NEUTRAL_AGAIN, 0
    elif kind == "needs-cofactor":
        point = ed25519.multiple_plus(r, ed25519.point_of_order_8())
    else:
        point = ed25519.multiple_plus(r)
    k = ed25519.challenge(point, public, message)
    return point + ((r + k * secret) % ed25519.L).to_bytes(32, "little")


# the neutral point, and another writing of it with a coordinate that is not below the prime of the field
NEUTRAL = (1).to_bytes(32, "little")
NEUTRAL_AGAIN = (ed25519.P + 1).to_bytes(32, "little")


def signature_cases():
    """The cases of vectors/signatures.json: key, message, signature and the answer of chapter 4.1."""
    message = b"synthetic message\n"
    torsion = ed25519.point_of_order_8()
    mixed = ed25519.multiple_plus(ed25519.secret_scalar(SEED), torsion)

    def with_challenge(public, multiple):
        """A message whose challenge under `public` is a multiple of 8, or is not."""
        point = altered_signature("plain", message)[:32]
        return next(text for text in (b"synthetic message %d\n" % number for number in itertools.count())
                    if (ed25519.challenge(point, public, text) % 8 == 0) == multiple)

    # with the neutral point as key, or one of order 8 and a challenge that is a multiple of 8, R = [S]B is enough
    r = 5
    alone = ed25519.multiple_plus(r) + r.to_bytes(32, "little")
    low = next(text for text in (b"synthetic message %d\n" % number for number in itertools.count())
               if ed25519.challenge(alone[:32], torsion, text) % 8 == 0)
    whole, part = with_challenge(mixed, True), with_challenge(mixed, False)
    good = ed25519.sign(SEED, message)
    rows = [("good", "A normal signature", PUBLIC, message, good, True),
            ("other-message", "The message was changed", PUBLIC, message + b"x", good, False)]
    rows += [(name, description, PUBLIC, message, altered_signature(name, message), False) for name, description in (
        ("s-not-reduced", "S plus the order of the group"),
        ("r-small-order", "R is the neutral point"),
        ("r-not-canonical", "R is the neutral point with a coordinate that is not below the prime"),
        ("needs-cofactor", "R has a part of order 8: only the equation with the cofactor holds"))]
    rows += [("key-neutral", "The key is the neutral point", NEUTRAL, message, alone, False),
             ("key-order-8", "The key is a point of order 8", torsion, low, alone, False),
             ("key-not-canonical", "The key has a coordinate that is not below the prime", NEUTRAL_AGAIN, message, alone,
              False),
             ("key-mixed-order", "The key has a part of order 8 that this message cancels: both equations hold", mixed,
              whole, altered_signature("plain", whole, mixed), True),
             ("key-mixed-order-needs-cofactor", "The same key, and only the equation with the cofactor holds", mixed,
              part, altered_signature("plain", part, mixed), False)]
    return [{"name": name, "description": description, "public_key": public.hex(), "message": text.hex(),
             "signature": signature.hex(), "valid": valid} for name, description, public, text, signature, valid in rows]


GOOD_COST = {"kdf": "argon2id-v19", "m": 65536, "t": 3, "p": 1, "salt": "0" * 32}


def encryption_records():
    """The cases `record_cases` of encryption.json: (name, description, record, whether a password can open it)."""
    def record(algorithm="xchacha20-poly1305", **changes):
        return {"algorithm": algorithm, "key_id": "test", "parameters": dict(GOOD_COST, **changes)}

    bare = record()
    del bare["parameters"]
    yield "encryption-smallest-cost", "The smallest cost of the key derivation", record(m=16, t=1, p=2), True
    yield "encryption-largest-cost", "The largest cost of the key derivation", record(m=1048576, t=4, p=16), True
    yield "encryption-unknown-algorithm", "Another algorithm", record("later"), False
    yield "encryption-without-parameters", "No parameters", bare, False
    yield "encryption-unknown-derivation", "Another key derivation", record(kdf="later"), False
    yield "encryption-memory-too-small", "Less than 8 KiB of memory for each lane", record(m=15, p=2), False
    yield "encryption-memory-too-large", "More than 1 GiB of memory", record(m=1048577, t=1), False
    yield "encryption-work-too-large", "More than 4 GiB of memory times passes", record(m=1048576, t=5), False
    yield "encryption-no-passes", "No passes", record(t=0), False
    yield "encryption-too-many-lanes", "17 lanes", record(p=17), False
    yield "encryption-cost-as-text", "A cost that is a text", record(m="65536"), False
    yield "encryption-salt-not-digits", "A salt that is not hexadecimal", record(salt="zz"), False
    yield "encryption-salt-upper-case", "A salt in upper case", record(salt="AB" * 16), False


def record_cases():
    cases = []
    for name, description, record, opens in encryption_records():
        case = {"name": name, "description": description, "encryption": record, "accepted": opens}
        if not opens:
            case["code"] = "EH3D-PKG-015"
        cases.append(case)
    return cases


def one_reading_vectors(ok, refused, finding):
    """What two readers could take in two ways before version 1.2 said it."""
    good = seal_entries(project())
    yield refused("zip64-extra-local", "A ZIP64 extra field only in the local header", zip_bytes(good, change={
        "project.json": {"local_extra": struct.pack("<2H2Q", 1, 16, 1, 1)}}), 5)
    entries = seal_entries(project(extra={"x-a/a.txt": b"a\n"}))
    for name, entry, branch in (("data-after-stream", "x-a/a.txt", "x-a"),
                                ("data-after-stream-of-a-record", "project.json", None)):
        yield ok(name, "Bytes after the end of the compressed data of %s" % entry, zip_bytes(entries, change={
            entry: {"packed": deflate_stored(dict(entries)[entry]) + b"hidden" * 5}}), [["EH3D-PKG-033", branch]])

    def marked(entry):
        files = project({"cnc": {"files": {"a.txt": b"a\n"}}})
        files[entry] = b"\xef\xbb\xbf" + files[entry]
        return build(files)

    yield refused("byte-order-mark-project", "A byte order mark before project.json", marked("project.json"), 15)
    yield finding("byte-order-mark-branch", "A byte order mark before branch.json", marked("cnc/branch.json"),
                  [(15, "cnc")])
    entries = seal_entries(project())
    entries[-1] = ("integrity.json", b"\xef\xbb\xbf" + entries[-1][1])
    yield refused("byte-order-mark-integrity", "A byte order mark before integrity.json", zip_bytes(entries), 10)

    def rounded(written, read):
        """A record signed with the number `read`, in whose text the number is then `written`."""
        files = project({"cnc": {"files": {"a.txt": b"a\n"}, "record": {"later": read}}}, sign=("cnc",))
        before, after = b'"later":%d' % read, b'"later":' + written
        files["cnc/branch.json"] = files["cnc/branch.json"].replace(before, after)
        return build(files)

    wrong = [(21, "cnc")]
    yield ok("signed-integer-exact", "A signed record with the integer 2 to the 53rd", rounded(b"9007199254740992", 2 ** 53),
             pubkey=True, require_signed=["cnc"])
    yield ok("signed-number-with-a-point", "The same number written with a point, which is read as the nearest double",
             rounded(b"9007199254740993.0", 2 ** 53), pubkey=True, require_signed=["cnc"])
    yield finding("signed-integer-not-exact", "A signed record with an integer that no double holds",
                  rounded(b"9007199254740993", 2 ** 53), wrong, pubkey=True)
    yield finding("signed-integer-not-exact-long", "The same with an integer above 64 bits",
                  rounded(b"36893488147419103233", 2 ** 65), wrong, pubkey=True)

    for kind, description in (("s-not-reduced", "A signature whose S is not below the order of the group"),
                              ("r-small-order", "A signature whose R is the neutral point"),
                              ("r-not-canonical", "A signature whose R is not canonical"),
                              ("needs-cofactor", "A signature that only the equation with the cofactor accepts")):
        files = project({"cnc": {"files": {"a.txt": b"a\n"}}}, sign=("cnc",))
        record = json.loads(files["cnc/branch.json"])
        message = canonical.signing_message("eh3d-branch-signature-v1", record)
        record["signature"]["value"] = altered_signature(kind, message).hex()
        files["cnc/branch.json"] = js(record)
        yield finding("signature-" + kind, description, build(files), wrong, pubkey=True)

    def in_parts(first, second, digest=None):
        digest = digest or canonical.sha256(first + second)
        index = {"schema": 1, "attachments": [{"sha256": digest, "name": "note.txt", "size": len(first + second),
                                               "kind": "text", "storage": "inside"}]}
        return build(project({"attachments": {"files": {
            "index.json": pretty(index), "blobs/%s/00000" % digest: first, "blobs/%s/00001" % digest: second}}}))

    def link(url):
        index = {"schema": 1, "attachments": [{"sha256": canonical.sha256(b"synthetic document\n"),
                                               "name": "a.pdf", "kind": "pdf", "storage": "link", "url": url}]}
        return build(project({"attachments": {"files": {"index.json": pretty(index)}}}))

    other, wrong = [["EH3D-PKG-032", "attachments"]], [(15, "attachments")]
    yield ok("attachment-in-parts", "An attachment in two parts", in_parts(b"synthetic ", b"attachment\n"))
    yield ok("attachment-in-parts-other-content", "Two parts that together are not the content of the identifier",
             in_parts(b"synthetic ", b"attachment\n", "1" * 64), other)
    yield ok("attachment-link", "A link, identified by the hash of a document that is not in the file",
             link("https://example.com/a.pdf"))
    yield ok("attachment-url-with-at-later", "An @ after the host part of an address",
             link("https://example.com?x=@"))
    yield ok("attachment-url-without-host", "An address without a host", link("https:///a.pdf"))
    longest = "https://example.com/" + "\u00f1" * 1014
    yield ok("attachment-url-longest", "An address of 2048 bytes", link(longest))
    yield finding("attachment-url-too-long", "An address of 2049 bytes and 1035 characters", link(longest + "a"), wrong)
    yield finding("attachment-inside-url-with-user", "A file inside with a user in its address",
                  attachment_index(url="https://user@example.com/a"), wrong)
    yield finding("production-operator-line-feed", "An operator with a line feed at the end", build(project(
        {"production": production_branch(operator="OP-07\n")})), [(15, "production")])

    def hidden(record, content=b"\x01" + bytes(40)):
        return build(project({"cad": {"files": {"a.bin": content}, "record": {"encryption": record}}}))

    closed = [["EH3D-PKG-031", "cad"]]
    for name, description, record, opens in encryption_records():
        yield ok(name, description, hidden(record), [] if opens else closed)
    record = {"algorithm": "xchacha20-poly1305", "key_id": "test", "parameters": GOOD_COST}
    yield ok("encrypted-file-too-short", "An encrypted file of 40 bytes", hidden(record, b"\x01" + bytes(39)), closed)
    yield ok("encrypted-file-other-version", "An encrypted file that does not start with 01",
             hidden(record, b"\x02" + bytes(40)), closed)


def png(size=0):
    """The start of a PNG file, padded: enough for a check that only looks at the kind of the file."""
    return b"\x89PNG\r\n\x1a\n" + bytes(size)


def later_vectors(ok, finding):
    """What version 1.2 adds: names, preview, extensions and records that agree with each other."""
    def named(*names):
        return build(project({"cnc": {"files": {"a.txt": b"a\n"}}}, extra={name: b"x\n" for name in names}))

    for name, description, entries in (
            ("name-for-windows", "A name with a character Windows does not take", ("x-a/what?.txt",)),
            ("name-turned-round", "A name with a character that turns the text round", ("x-a/photo\u202egnp.exe",)),
            ("name-invisible", "A name with a character nobody sees", ("x-a/no\u200bte.txt",)),
            ("name-filler", "A name with a letter that has no shape", ("x-a/a\u3164.txt",)),
            ("file-and-folder", "A name that is a file and a folder", ("x-a/part", "x-a/Part/one.txt"))):
        yield ok(name, description, named(*entries), [["EH3D-PKG-027", "x-a"]])
    yield ok("name-in-any-script", "Names in several scripts, with joiners and accents",
             named("x-a/\u90e8\u54c1.txt", "x-a/\u0645\u06cc\u200c\u062e\u0648\u0627\u0647\u0645.txt",
                   "x-a/pi\u00e8ce.txt"))
    yield ok("name-with-a-final-sigma", "Two names that stay two: the full lower-casing ends the first in a final sigma",
             named("x-a/A\u03a3", "x-a/a\u03c3"))

    def preview(name="preview/board.png", data=None, stored=None):
        files = {"meta/meta.json": pretty({"schema": 1, "title": {"en": "Synthetic"}, "preview": name}),
                 stored or name: png() if data is None else data}
        return build(project({"common": {"files": files}}))

    shaped = dict(outline(), version=2,
                  cutouts=[[[1000000, 1000000], [3000000, 1000000], [3000000, 3000000]]],
                  keepouts=[{"kind": "place", "side": "top", "height": 5000000,
                             "outline": [[9000000, 0], [12000000, 0], [12000000, 4000000]]}])
    yield ok("outline-with-cutouts", "outline2d version 2, with a cutout and a keep-out", build(project(
        {"pcb": {"files": {"board.json": js(board()), "outline2d.json": js(shaped)}}})))

    unusable = [["EH3D-PKG-030", "common"]]
    yield ok("preview", "A picture of the project", preview())
    yield ok("preview-missing", "A preview that is not in the file", preview(stored="preview/other.png"),
                  unusable)
    yield ok("preview-other-kind", "A preview whose content is not of its extension",
                  preview("preview/board.png", b"<svg/>\n"), unusable)
    yield ok("preview-active", "A preview of a kind that is not a plain picture",
                  preview("preview/board.svg", b"<svg/>\n"), unusable)
    yield ok("preview-too-large", "A preview above 2 MiB", preview(data=png(2 * 1024 * 1024)), unusable)
    yield ok("preview-not-a-name", "A preview member of somebody else, from before it had a meaning",
             build(project({"common": {"files": {"meta/meta.json": pretty({"preview": {"width": 3}})}}})), unusable)
    yield ok("attachment-name-unsafe", "The name of an attachment that not every program takes",
             attachment_index(name="a, b.txt"), [["EH3D-PKG-027", "attachments"]])
    yield finding("reference-list-null", "null in the place of a list", build(project(
        {"cnc": {"files": {"a.txt": b"a\n"}, "record": {"depends": None}}})), [(15, "cnc")])

    unset = dict.fromkeys(("license", "revision", "customer", "preview"))
    yield ok("null-in-optional-members", "null in optional members that are no list and no text", build(project(
        {"common": {"files": {"meta/meta.json": pretty(unset)}},
         "cnc": {"files": {"a.txt": b"a\n"},
                 "record": dict.fromkeys(("seal", "signature", "encryption", "project_id"))}},
        record=dict.fromkeys(("created", "modified", "seal", "signature")))))
    yield finding("text-null", "null in the place of a text in several languages", build(project(
        {"common": {"files": {"meta/meta.json": pretty({"title": None})}}})), [(15, "common")])

    note = {"extension.json": pretty({"schema": 1, "name": {"en": "Synthetic extension"}, "vendor": "Example",
                                      "homepage": "https://example.com/"}), "data.bin": b"\x01"}
    yield ok("extension-described", "An extension that says what it is", build(project({"x-other": {"files": note}})))
    yield ok("extension-record-not-judged", "The record of an extension is never a finding",
             build(project({"x-other": {"files": {"extension.json": b"{\n"}}})))

    def covered(sign=True, stated=None, change=None):
        listed = [{"id": "x-other", "content_hash": canonical.content_hash(note)}] if stated is None else stated
        files = project({"cnc": {"files": {"a.txt": b"a\n"}}, "x-other": {"files": note}},
                        record={"extensions": listed}, sign_project=sign)
        files.update(change or {})
        return build(files)

    yield ok("extensions-signed", "A project signature that covers the extensions", covered(), pubkey=True,
             require_project=True)
    yield ok("extensions-unsigned", "extensions is not judged without a signature", covered(False, stated=[]))
    stale = [["EH3D-PKG-029", None]]
    yield ok("extensions-changed", "An extension changed under the signature",
             covered(change={"x-other/data.bin": b"\x02"}), stale, pubkey=True)
    yield ok("extensions-added", "An extension added under the signature",
             covered(change={"x-later/a.bin": b"\x02"}), stale, pubkey=True)
    yield ok("extensions-removed", "A writer of 1.1 left the extension out, kept the member and signed again",
             build(project({"cnc": {"files": {"a.txt": b"a\n"}}}, record={
                 "extensions": [{"id": "x-other", "content_hash": "1" * 64}]}, sign_project=True)), stale,
             pubkey=True, require_project=True)
    yield ok("extensions-of-somebody-else", "A member of that name that is no list, from before it had a meaning",
             build(project({"cnc": {"files": {"a.txt": b"a\n"}}}, record={"extensions": {}}, sign_project=True)),
             stale, pubkey=True)

    def tested(target="mcu"):
        branch = test_branch()
        record = json.loads(branch["files"]["test.json"])
        record["steps"].append({"id": "boot", "title": {"en": "Boot"}, "kind": "program",
                                "firmware": {"target": target, "image": "app"}})
        return {"files": {"test.json": pretty(record)}}

    def lot(steps, result="pass", version=1, programmed=None, built=None, verified=(True,), plan=None):
        unit = {"serial": "SN1", "result": result}
        if steps is not None:
            unit["test"] = {"plan": "node-test", "version": version, "steps": steps}
        if programmed:
            unit["programmed"] = [{"target": "mcu", "image": "app", "sha256": programmed, "verified": good}
                                  for good in verified]
        record = {"schema": 1, "lot": "lot-1", "project_id": HEAD_ID, "quantity": 1}
        if built or plan:
            record["built_from"] = {key: value for key, value in (("firmware", built), ("test", plan)) if value}
        return {"files": {"lots/lot-1/lot.json": pretty(record), "lots/lot-1/units.jsonl": js(unit)}}

    def together(**branches):
        return build(project(branches))

    rail, boot = {"id": "rail", "pass": True, "value": 3.3}, {"id": "boot", "pass": True}
    image = canonical.sha256(firmware_branch()["files"]["images/mcu/app.bin"])
    built = canonical.content_hash(firmware_branch()["files"])
    apart = [["EH3D-PKG-028", "production"]]
    yield ok("lot-agrees", "A lot that agrees with the plan and the images", together(
        firmware=firmware_branch(), test=tested(), production=lot([rail, boot], programmed=image, built=built)))
    yield ok("lot-of-another-plan", "A lot tested with another version of the plan is not compared", together(
        test=tested(), production=lot([], version=2)))
    yield ok("lot-of-other-images", "A lot built from other images is not compared", together(
        firmware=firmware_branch(), production=lot([rail], programmed="1" * 64, built="2" * 64)))
    yield ok("lot-failed-unit", "A unit that failed may lack steps", together(
        test=tested(), production=lot([rail], result="fail")))
    yield ok("test-firmware-unknown", "A step whose test firmware is not in the file", together(
        firmware=firmware_branch(), test=tested("other")), [["EH3D-PKG-028", "test"]])
    yield ok("lot-pass-without-step", "A unit passed without a required step", together(
        test=tested(), production=lot([rail])), apart)
    yield ok("lot-pass-outside-limits", "A step passed with a value outside its limits", together(
        test=test_branch(), production=lot([dict(rail, value=5)])), apart)
    yield ok("lot-unknown-step", "A result of a step that the plan does not have", together(
        test=test_branch(), production=lot([rail, {"id": "other", "pass": True}])), apart)
    yield ok("lot-other-image", "A unit programmed with an image the branch does not have", together(
        firmware=firmware_branch(), production=lot([rail], programmed="1" * 64, built=built)), apart)

    yield ok("lot-pass-without-test", "A unit passed without any result of the plan", together(
        test=test_branch(), production=lot(None)), apart)
    yield ok("lot-of-another-plan-without-test", "A unit without results, of a lot that says it had another plan",
             together(test=test_branch(), production=lot(None, plan="1" * 64)))
    yield ok("lot-last-result-fails", "A step that passed and failed later", together(
        test=test_branch(), production=lot([rail, dict(rail, **{"pass": False, "value": 5})])), apart)
    yield ok("lot-last-result-passes", "A unit that was repaired: the last result of each step counts", together(
        firmware=firmware_branch(), test=test_branch(), production=lot(
            [dict(rail, **{"pass": False, "value": 5}), rail], programmed=image, built=built, verified=(False, True))))
    yield ok("lot-pass-without-number", "A step with limits passed without a number", together(
        test=test_branch(), production=lot([{"id": "rail", "pass": True}])), apart)
    yield ok("lot-pass-number-as-text", "A step with limits passed with a number written as text", together(
        test=test_branch(), production=lot([dict(rail, value="3.3")])), apart)
    yield ok("lot-pass-not-verified", "A unit passed with an image that was not verified", together(
        firmware=firmware_branch(), production=lot(None, programmed=image, built=built, verified=(False,))), apart)

    def manual(**others):
        branch = product_branch()
        record = json.loads(branch["files"]["product.json"])
        record["manuals"] = [{"lang": "en", "path": "docs/project/manual.pdf"}]
        branch["files"]["product.json"] = pretty(record)
        return build(project(dict({"product": branch}, **others)))

    yield ok("manual-missing", "A manual that is not in the file", manual(), [["EH3D-PKG-028", "product"]])
    yield ok("manual-left-out-of-a-package", "A package may leave the manual out",
             manual(common=release_branch("ems", ())))


def writing_cases():
    """The cases of chapter 11.3: (name, description, before, operation, expected bytes or code)."""
    new = {"format_version": "1.2.0"}
    when = "2000-01-02T00:00:00Z"

    def make(branches, record=None, **options):
        return build(project(branches, record=dict(new, **(record or {})), **options))

    def cnc(text=b"a\n", app_version="0.1.0", **record):
        return {"files": {"a.txt": text, "later/kept.bin": b"\x00\x01"}, "record": dict(record, app_version=app_version)}

    def put(branch="cnc", files=None, **changes):
        operation = {"do": "write", "branch": branch, "app": "cnc", "app_version": "0.2.0", "format": "1.0",
                     "files": {name: data.hex() for name, data in (files or {"a.txt": b"b\n"}).items()},
                     "modified": when}
        operation.update(changes)
        return operation

    after = {"modified": when}
    others = {"later": {"files": {"data.bin": b"\x00\x01"}}, "x-other": {"files": {"note.txt": b"kept\n"}}}
    unknown = {"later": {"value": [1, {"deep": True}]}}
    yield ("write", "A file of the branch changes", make({"cnc": cnc()}), put(),
           make({"cnc": cnc(b"b\n", "0.2.0")}, after))
    yield ("write-new-branch", "The branch was not there", make({"pcb": pcb_branch()}), put(),
           make({"pcb": pcb_branch(), "cnc": {"files": {"a.txt": b"b\n"}, "record": {"app_version": "0.2.0"}}}, after))
    yield ("write-delete-file", "A file of the branch goes, unknown files stay",
           make({"cnc": {"files": dict(cnc()["files"], **{"b.txt": b"b\n"})}}), put(delete=["a.txt"], files={"c.txt": b"c\n"}),
           make({"cnc": {"files": {"b.txt": b"b\n", "c.txt": b"c\n", "later/kept.bin": b"\x00\x01"},
                         "record": {"app_version": "0.2.0"}}}, after))
    yield ("write-keeps-unknown", "Unknown members, branches, extensions and the audit log stay",
           make(dict(others, cnc=cnc(**unknown)), unknown, extra={"audit/log.jsonl": b"{}\n"}), put(),
           make(dict(others, cnc=cnc(b"b\n", "0.2.0", **unknown)), dict(after, **unknown),
                extra={"audit/log.jsonl": b"{}\n"}))
    yield ("write-keeps-newer-minor", "A branch of a newer minor keeps its number", make({"cnc": cnc(format="1.3")}),
           put(), make({"cnc": cnc(b"b\n", "0.2.0", format="1.3")}, after))
    yield ("write-keeps-format-version", "A project of a newer minor keeps its number",
           make({"cnc": cnc()}, {"format_version": "1.9.0"}), put(),
           make({"cnc": cnc(b"b\n", "0.2.0")}, dict(after, format_version="1.9.0")))
    two_signed = {"cnc": cnc(), "laser": {"files": {"l.txt": b"l\n"}}}
    yield ("write-drops-signatures", "The signatures of the project and the branch go, that of another branch stays",
           make(two_signed, sign=("cnc", "laser"), sign_project=True), put(),
           make(dict(two_signed, cnc=cnc(b"b\n", "0.2.0")), after, sign=("laser",)))
    yield ("write-updates-record-hash", "record_hash follows the new record", make({"cnc": cnc()}, bind_records=True),
           put(), make({"cnc": cnc(b"b\n", "0.2.0")}, after, bind_records=True))
    source = {"files": {"a.txt": b"a\n"}}
    derived = {"files": {"l.txt": b"l\n"}, "depends": [("cnc", "file", ["l.txt"])]}
    old = canonical.content_hash(source["files"])
    stale = [{"branch": "cnc", "hash": old, "format": "1.0", "artifact": "file", "artifact_version": 1,
              "uses": ["l.txt"]}]
    yield ("write-leaves-derived-data", "Data made from the branch is not touched and is out of date (019)",
           make({"cnc": source, "laser": derived}), put(),
           make({"cnc": {"files": {"a.txt": b"b\n"}, "record": {"app_version": "0.2.0"}},
                 "laser": {"files": derived["files"], "record": {"depends": stale}}}, after))
    yield ("remove-branch", "The references to the branch go with it, and the signature of their record",
           make({"cnc": source, "laser": derived}, sign=("laser",)), put(do="remove", files={}),
           make({"laser": {"files": derived["files"]}}, after))
    noted = {"files": {"note.txt": b"a\n"}, "record": {"app": "pcb"}}
    yield ("write-shared-branch", "A shared branch is written by any program, which puts its name",
           make({"common": noted}), put("common", files={"note.txt": b"b\n"}),
           make({"common": {"files": {"note.txt": b"b\n"}, "record": {"app": "cnc", "app_version": "0.2.0"}}}, after))
    seal = {"seal": {"by": "test", "at": "2000-01-01"}}
    encryption = {"encryption": {"algorithm": "xchacha20-poly1305", "key_id": "test", "parameters": {
        "kdf": "argon2id-v19", "m": 65536, "t": 3, "p": 1, "salt": "0" * 32}}}
    hidden = {"files": {"l.txt": b"\x01" + bytes(56)}, "record": encryption}
    yield ("remove-branch-named-by-encrypted", "The reference of an encrypted branch goes too: its record is in clear",
           make({"cnc": source, "laser": dict(hidden, depends=derived["depends"])}, sign=("laser",)),
           put(do="remove", files={}), make({"laser": hidden}, after))
    broken = project({"cnc": cnc()})
    broken["cnc/branch.json"] = b"{\n"
    damaged = zip_bytes(seal_entries(project({"cnc": cnc()}), wrong=("cnc/a.txt",)))
    for name, description, before, operation, number in (
            ("refuse-other-program", "The branch belongs to another program", make({"laser": derived_free()}),
             put("laser"), 17),
            ("refuse-create-other-program", "A new branch that is that of another program", make({"cnc": cnc()}),
             put("pcb"), 17),
            ("refuse-create-other-docs", "The documents of another program", make({"cnc": cnc()}),
             put("docs/pcb"), 17),
            ("refuse-remove-absent", "The branch to remove is not there", make({"laser": derived_free()}),
             put(do="remove", files={}), 15),
            ("refuse-remove-named-by-sealed", "A sealed branch refers to the branch to remove", make(
                {"cnc": source, "laser": dict(derived, record=seal)}), put(do="remove", files={}), 20),
            ("refuse-sealed-project", "The project is sealed", make({"cnc": cnc()}, seal), put(), 20),
            ("refuse-sealed-branch", "The branch is sealed", make({"cnc": cnc(**seal)}), put(), 20),
            ("refuse-newer-major", "The branch has another major", make({"cnc": cnc(format="2.0")}), put(), 24),
            ("refuse-clear-over-encrypted", "A clear branch over an encrypted one", make(
                {"cnc": {"files": {"a.txt": b"\x01" + bytes(56)}, "record": encryption}}), put(), 23),
            ("refuse-unreadable-record", "The record of the branch cannot be read", build(broken), put(), 15),
            ("refuse-damaged-project", "The integrity of the project fails", damaged, put(), 10),
            ("refuse-bad-name", "A name that leaves the branch", make({"cnc": cnc()}), put(files={"../b.txt": b"b"}), 1),
            ("refuse-name-not-portable", "A new name that some systems cannot hold", make({"cnc": cnc()}),
             put(files={"what?.txt": b"b"}), 1)):
        yield (name, description, before, operation, "EH3D-PKG-%03d" % number)


def derived_free():
    return {"files": {"l.txt": b"l\n"}}


def writing_files():
    """The files of vectors/writing and the list of vectors/writing.json."""
    files, cases = {}, []
    for name, description, before, operation, expected in writing_cases():
        case = {"name": name, "description": description, "before": "writing/%s.before.eh3d" % name,
                "operation": operation}
        files[case["before"]] = before
        if isinstance(expected, str):
            case["refused"] = expected
        else:
            case["after"] = "writing/%s.after.eh3d" % name
            files[case["after"]] = expected
        case["sha256"] = {key: canonical.sha256(files[case[key]]) for key in ("before", "after") if key in case}
        cases.append(case)
    return files, cases


def vectors():
    """Yield (group, name, description, bytes, open, findings, options)."""
    def ok(name, description, blob, findings=(), **options):
        return ("valid", name, description, blob, "ok", list(findings), options)

    def refused(name, description, blob, number):
        return ("invalid", name, description, blob, "EH3D-PKG-%03d" % number, [], {})

    def finding(name, description, blob, found, **options):
        return ("invalid", name, description, blob, "ok",
                [["EH3D-PKG-%03d" % n, b] for n, b in found], options)

    base = project()
    yield ok("minimal", "A project without branches", build(base))
    yield ok("two-branches", "pcb and cad with a reference", build(project(two())))
    yield ok("program-record", "A 3dp branch with its program record", build(project(
        {"3dp": {"files": {"3dp.json": pretty({"schema": 1, "plate": "plate/plate.json"}),
                           "plate/plate.json": pretty({"parts": []})}}})))
    yield ok("unknown-branch-and-extension", "A branch nobody knows and an x- folder", build(project(
        {"later": {"files": {"data.bin": b"\x00\x01"}}, "x-other": {"files": {"note.txt": b"kept\n"}}})))
    yield ok("meta-and-documents", "common/meta and docs/project", build(project(docs_branches())))
    yield ok("attachments", "One file inside and one link", build(project(attachment_branch())))
    yield ok("origin-report", "An import with its original and report", build(project(origin_branch())))
    yield ok("manufacturing-job", "A job in the launcher shape", build(project(
        {"manufacturing": {"files": {"project.json": pretty(job()), "layers/top.gbr": b"M02*\n"}}})))
    yield ok("newer-minor", "format_version 1.1.0 with unknown members is read",
             build(project(record={"format_version": "1.1.0", "added_later": {"k": 1}})))
    yield ok("newer-branch-minor", "A branch of format 1.3 with unknown members", build(project(
        {"cnc": {"files": {"a.txt": b"a\n"}, "record": {"format": "1.3", "added_later": True}}})))
    yield ok("old-identifier", "A project made before UUID version 7 keeps its identifier",
             build(project(record={"id": "00000000-0000-4000-8000-000000000001"})))
    audit = canonical.data({"action": "save", "app": "pcb", "app_version": "0.1.0",
                            "at": "2000-01-01T00:00:00Z", "branch": "pcb"})
    yield ok("audit-log", "With audit/log.jsonl", build(project({"pcb": pcb_branch()}, extra={"audit/log.jsonl": audit})))
    yield ok("newer-patch", "format_version 1.0.9 is read", build(project(record={"format_version": "1.0.9"})))
    yield ok("future-minor", "format_version 1.9.0, a minor later than this one, with unknown members is read",
             build(project(record={"format_version": "1.9.0", "added_later": {"k": 1}})))
    yield ok("unknown-members", "Unknown members in the records", build(project(
        {"cnc": {"files": {"a.txt": b"a\n"}, "record": {"later": {"value": 1}}}}, record={"later": [1, 2]})))
    loose = project()
    loose["project.json"] = pretty(json.loads(loose["project.json"]))
    yield ok("not-canonical", "An indented project.json is read", build(loose))
    yield ok("sealed", "A sealed project opens", build(project(record={"seal": {"by": "test", "at": "2000-01-01"}})))
    signed = build(project(two(), sign=("pcb", "cad"), sign_project=True))
    yield ok("signed", "Branch and project signatures", signed, pubkey=True, require_signed=["cad", "pcb"],
             require_project=True)
    yield ok("signed-without-key", "Signatures not judged without the key", signed)
    yield ok("encrypted-branch", "An encrypted branch is not decrypted to open (opaque bytes)", build(project(
        {"cad": {"files": {"project.phoenixproj": b"\x01" + bytes(56)},
                 "record": {"encryption": {"algorithm": "xchacha20-poly1305", "key_id": "test",
                                           "parameters": {"kdf": "argon2id-v19", "m": 65536, "t": 3, "p": 1,
                                                          "salt": "0" * 32}}}}})))
    stale = project(two())
    record = json.loads(stale["cad/branch.json"])
    record["depends"][0]["hash"] = "1" * 64
    stale["cad/branch.json"] = js(record)
    yield ok("stale-reference", "The source changed after the data was derived", build(stale),
             [["EH3D-PKG-019", "cad"]])

    yield ok("newer-document-kind-and-language", "A document kind and languages of a later version are ignored",
             docs_of([{"path": "a.stl", "kind": "model", "title": {"en": "Part", "ko": "x"}, "lang": "ko"}], ["a.stl"]))
    yield ok("translation-without-lang", "A translation where neither document states a language", docs_of(
        [{"path": "a.md", "kind": "markdown", "title": {"en": "A"}},
         {"path": "b.md", "kind": "markdown", "title": {"en": "B"}, "translation_of": "a.md"}], ["a.md", "b.md"]))
    yield ok("attachments-without-schema", "An attachment index without schema, with danger and added",
             attachment_index(danger="later-danger", added="2000-01-01T00:00:00Z"))
    yield ok("signed-newer-members", "Signatures over members of a later version", signed_newer_members(),
             pubkey=True, require_signed=["cad"], require_project=True)
    yield ok("unknown-signature-algorithm", "An algorithm of a later version is not judged, with the key at hand",
             other_algorithm(), pubkey=True)

    yield from fabrication_vectors(ok, finding)
    yield from export_vectors(ok, finding)
    yield from strict_vectors(ok, refused, finding)
    yield from later_vectors(ok, finding)
    yield from one_reading_vectors(ok, refused, finding)

    good = seal_entries(base)
    yield refused("data-after-end", "Bytes after the end record", zip_bytes(good, tail=b"x"), 7)
    yield refused("truncated", "The file is cut", zip_bytes(good)[:-30], 7)
    yield refused("crc-mismatch", "Wrong CRC", zip_bytes(good, change={"project.json": {"crc": 1}}), 7)
    yield refused("size-mismatch", "The entry gives more bytes than announced",
                  zip_bytes(good, change={"project.json": {"size": 5}}), 7)
    yield refused("too-large", "An entry announced above the limit",
                  zip_bytes(good, change={"project.json": {"size": 300 * 1024 * 1024}}), 11)
    yield refused("too-many-entries", "More entries announced than the limit", zip_bytes(good, count=50001), 11)
    yield refused("stored-method", "A stored entry", zip_bytes(good, change={"project.json": {"method": 0}}), 6)
    yield refused("zip-encryption", "An encrypted entry", zip_bytes(good, change={"project.json": {"flags": 1}}), 6)
    yield refused("flags", "A reserved flag", zip_bytes(good, change={"project.json": {"flags": 0x0010}}), 8)
    yield refused("symbolic-link", "A Unix symbolic link",
                  zip_bytes(good, change={"project.json": {"external": 0o120777 << 16}}), 3)
    yield refused("zip64-extra", "A ZIP64 extra field", zip_bytes(
        good, change={"project.json": {"extra": struct.pack("<2HQ", 1, 8, 1)}}), 5)

    yield refused("local-name-mismatch", "The local header has another name",
                  zip_bytes(good, change={"project.json": {"local_name": b"projekt.json"}}), 7)
    yield refused("integrity-too-large", "integrity.json announced above its limit",
                  zip_bytes(good, change={"integrity.json": {"size": 64 * 1024 * 1024 + 1}}), 11)
    for name, entry, description, files in (
            ("branch-record-too-large", "cnc/branch.json", "branch.json announced above 16 MiB",
             project({"cnc": {"files": {"a.txt": b"a\n"}}})),
            ("optional-record-too-large", "common/meta/meta.json", "An optional record announced above 16 MiB",
             project(docs_branches()))):
        yield refused(name, description, zip_bytes(seal_entries(files),
                                                   change={entry: {"size": 16 * 1024 * 1024 + 1}}), 11)
    audit_files = project(extra={"audit/log.jsonl": audit})
    yield refused("audit-log-too-large", "The audit log announced above 64 MiB", zip_bytes(
        seal_entries(audit_files), change={"audit/log.jsonl": {"size": 64 * 1024 * 1024 + 1}}), 11)
    yield refused("empty-id", "An empty identifier", build(project(record={"id": ""})), 15)
    yield refused("long-id", "An identifier of 129 characters", build(project(record={"id": "a" * 129})), 15)
    yield refused("empty-name", "An empty name", build(project(record={"name": ""})), 15)

    def with_entry(name, data=b"x", **change):
        files = project()
        files[name] = data
        return zip_bytes(seal_entries(files), change={name: change} if change else None)

    yield ok("encrypted-known-password", "Encrypted branches that the password of encryption.json opens",
             encrypted_project())
    signed_one = project({"cnc": {"files": {"a.txt": b"a\n"}}}, sign_project=True)
    record = json.loads(signed_one["cnc/branch.json"])
    record["seal"] = {"by": "somebody else", "at": "2000-01-02"}
    signed_one["cnc/branch.json"] = js(record)
    signed_one["x-added/later.txt"] = b"added after signing\n"
    signed_one["audit/log.jsonl"] = audit
    yield ok("project-signature-scope", "A project signature does not cover branch.json, x- folders or audit/",
             build(signed_one), pubkey=True, require_project=True)

    shown = seal_entries(project({"cnc": {"files": {"a.txt": b"shown\n"}}}))
    hidden = [(name, b"other\n" if name == "cnc/a.txt" else data) for name, data in shown]
    yield ok("comment-with-a-second-directory", "The comment holds another directory, which is not the file",
             two_directories(shown, hidden))

    plain = zip_bytes(good)
    at_end = len(plain) - 22
    yield refused("several-disks", "The end record names another disk", patched(plain, -18, b"\x01\x00"), 7)
    yield refused("spare-bytes-in-directory", "Bytes between the central directory and the end record",
                  plain[:at_end] + bytes(8) + plain[at_end:], 7)
    yield refused("zip64-locator", "A ZIP64 locator before the end record",
                  plain[:at_end] + b"PK\x06\x07" + bytes(16) + plain[at_end:], 5)
    yield refused("strong-encryption", "The strong encryption flag",
                  zip_bytes(good, change={"project.json": {"flags": 0x0040}}), 6)
    yield refused("device-entry", "A Unix character device",
                  zip_bytes(good, change={"project.json": {"external": 0o020644 << 16}}), 3)
    yield refused("directory-attribute", "An entry with the directory attribute",
                  zip_bytes(good, change={"project.json": {"external": (0o100644 << 16) | 0x10}}), 4)
    yield refused("name-not-nfc", "A name that is not in normal form C", with_entry("x-a/e\u0301"), 1)
    yield refused("name-too-long", "A name of 241 bytes", with_entry("x-a/" + "a" * 237), 1)
    yield refused("colon", "A colon", with_entry("x-a/c:d"), 1)
    yield refused("control-character", "A control character", with_entry("x-a/a\tb"), 1)
    yield refused("trailing-space", "A part ending in a space", with_entry("x-a/b "), 1)
    yield refused("empty-part", "An empty part", with_entry("x-a//b"), 1)
    yield refused("leading-slash", "A name starting with a slash", with_entry("/x-a"), 1)
    yield refused("reserved-superscript", "A device name with a superscript digit", with_entry("x-a/com\u00b9.txt"), 1)
    accents = project()
    accents["x-a/\u00c9"] = b"1"
    accents["x-a/\u00e9"] = b"2"
    yield refused("duplicate-name-not-ascii", "Non-ASCII names differing only in case", build(accents), 2)
    yield refused("file-under-docs", "A file directly under docs/", with_entry("docs/readme.txt"), 9)
    yield refused("bad-segment", "A folder that is not a branch identifier", with_entry("Bad_Name/a"), 9)

    def integrity(name, description, change):
        entries = seal_entries(project({"cnc": {"files": {"a.txt": b"a"}}}))
        record = json.loads(entries[-1][1])
        change(record)
        entries[-1] = ("integrity.json", js(record))
        return refused(name, description, zip_bytes(entries), 10)

    yield integrity("integrity-algorithm", "Another algorithm", lambda r: r.update(algorithm="sha1"))
    yield integrity("integrity-missing-entry", "A listed entry that is not there",
                    lambda r: r["files"].update({"cnc/gone.txt": {"sha256": ZERO, "size": 0}}))
    yield integrity("integrity-lists-itself", "The record lists itself",
                    lambda r: r["files"].update({"integrity.json": {"sha256": ZERO, "size": 0}}))
    yield integrity("integrity-size-differs", "A listed size differs",
                    lambda r: r["files"]["cnc/a.txt"].update(size=2))
    yield integrity("integrity-size-not-integer", "A size that is true instead of 1",
                    lambda r: r["files"]["cnc/a.txt"].update(size=True))

    big = project({"cnc": {"files": {"a.txt": b"a\n"}}})
    yield refused("data-entry-too-large", "An entry under cnc/ announced above 1 GiB", zip_bytes(
        seal_entries(big), change={"cnc/a.txt": {"size": 1024 * 1024 * 1024 + 1}}), 11)
    names = ["cnc/%d.bin" % number for number in range(4)]
    many = project({"cnc": {"files": {name[4:]: b"a" for name in names}}})
    yield refused("total-too-large", "Entries that announce more than 4 GiB together", zip_bytes(
        seal_entries(many), change={name: {"size": 1024 * 1024 * 1024} for name in names}), 11)
    yield refused("older-major", "format_version 0.9.0", build(project(record={"format_version": "0.9.0"})), 13)
    yield refused("version-with-other-digits", "format_version written with digits outside ASCII",
                  build(project(record={"format_version": "\uff11.0.0"})), 15)
    yield refused("schema-not-integer", "schema of project.json is true", build(project(record={"schema": True})), 15)
    fraction = project()
    fraction["project.json"] = fraction["project.json"].replace(b'"schema":1', b'"schema":1.0')
    yield refused("schema-with-a-point", "schema of project.json is 1.0, which is not written as an integer",
                  build(fraction), 15)
    unlisted = project()
    unlisted["project.json"] = js({key: value for key, value in json.loads(unlisted["project.json"]).items()
                                   if key != "branches"})
    yield refused("no-branches", "project.json without its list of branches", build(unlisted), 15)
    yield refused("created-not-text", "created is a number", build(project(record={"created": 5})), 15)

    def record_of(name, description, changes, codes=(15,)):
        return finding(name, description, build(project({"cnc": {"files": {"a.txt": b"a\n"}, "record": changes}})),
                       [(code, "cnc") for code in codes])

    def reference(**changes):
        item = {"branch": "laser", "hash": ZERO, "format": "1.0", "artifact": "file", "artifact_version": 1}
        item.update(changes)
        return {"depends": [item]}

    broken_record = project({"cnc": {"files": {"a.txt": b"a\n"}}})
    broken_record["cnc/branch.json"] = b"{\n"
    yield finding("branch-record-not-json", "branch.json is not JSON", build(broken_record), [(15, "cnc")])
    yield record_of("branch-app-empty", "An empty app", {"app": ""})
    yield record_of("branch-format-not-a-version", "format is not major.minor", {"format": "1"})
    yield record_of("branch-format-other-digits", "format written with digits outside ASCII", {"format": "\uff11.0"})
    yield record_of("branch-hash-malformed", "content_hash is not 64 hexadecimal digits", {"content_hash": "X"})
    yield record_of("branch-schema-zero", "schema 0", {"schema": 0})
    yield record_of("branch-schema-not-integer", "schema of branch.json is true", {"schema": True})
    yield record_of("reference-to-itself", "A reference to the same branch", reference(branch="cnc"), (18,))
    yield record_of("reference-bad-hash", "A reference with a malformed hash", reference(hash="X"), (18,))
    yield record_of("reference-no-artifact", "A reference without an artifact", reference(artifact=""), (18,))
    yield record_of("reference-negative-version", "A negative artifact_version", reference(artifact_version=-1))

    one = {"cnc": {"files": {"a.txt": b"a\n"}}}
    moved = project(one, sign_project=True)
    head = json.loads(moved["project.json"])
    head["branches"][0]["content_hash"] = "3" * 64
    moved["project.json"] = js(head)
    yield finding("project-signature-stale-index", "A signed index that does not match the file", build(moved),
                  [(16, "cnc"), (21, None)], pubkey=True)
    upper = project(one, sign=("cnc",))
    record = json.loads(upper["cnc/branch.json"])
    record["signature"]["value"] = record["signature"]["value"].upper()
    upper["cnc/branch.json"] = js(record)
    yield finding("signature-value-upper-case", "A signature written in upper case", build(upper), [(21, "cnc")],
                  pubkey=True)
    yield finding("signature-required-key-unknown", "A required signature and no key", build(project(one, sign=("cnc",))),
                  [(22, "cnc")], require_signed=["cnc"])

    for name, description, meta in (("meta-tags-not-a-list", "tags is a text", {"tags": "a"}),
                                    ("meta-revision-not-text", "revision is a number", {"revision": 2}),
                                    ("meta-schema-not-integer", "schema of meta.json is a text", {"schema": "1"})):
        yield finding(name, description, build(project({"common": {"files": {"meta/meta.json": pretty(meta)}}})),
                      [(15, "common")])
    yield finding("document-index-not-a-list", "documents is an object", build(project(
        {"docs/project": {"files": {"index.json": js({"documents": {}})}}})), [(15, "docs/project")])
    yield finding("component-not-an-object", "A link to a part that is a text", attachment_index(components=["R1"]),
                  [(15, "attachments")])
    yield finding("document-kind-empty", "An empty kind", docs_of(
        [{"path": "a.md", "kind": "", "title": {"en": "A"}}], ["a.md"]), [(15, "docs/project")])
    yield finding("attachment-inside-bad-url", "A file inside with an address that is not one",
                  attachment_index(url="x"), [(15, "attachments")])
    report = origin_branch()
    broken = json.loads(report["pcb"]["files"]["origin/report.json"])
    broken["read"][0]["reason"] = 5
    report["pcb"]["files"]["origin/report.json"] = js(broken)
    yield finding("report-reason-not-text", "A reason that is a number", build(project(report)), [(15, "pcb")])

    yield finding("document-kind-mismatch", "A markdown document that is not .md", docs_of(
        [{"path": "a.txt", "kind": "markdown", "title": {"en": "A"}}], ["a.txt"]), [(15, "docs/project")])
    yield finding("document-listed-twice", "A path listed twice", docs_of(
        [{"path": "a.md", "kind": "markdown", "title": {"en": "A"}}] * 2, ["a.md"]), [(15, "docs/project")])
    yield finding("attachment-url-with-user", "A link with a user in its address", attachment_index(
        storage="link", url="https://user@example.com/a"), [(15, "attachments")])
    yield finding("attachment-size-differs", "The parts do not add up to the size", attachment_index(size=1),
                  [(15, "attachments")])
    yield finding("component-two-names", "A link to a part with two names", attachment_index(
        components=[{"reference": "R1", "value": "10k"}]), [(15, "attachments")])
    for name, description, meta in (("meta-bad-license", "A licence that is not an identifier", {"license": "a;b"}),
                                    ("meta-bad-url", "A link that is not http", {"links": [
                                        {"title": {"en": "x"}, "url": "ftp://example.com/"}]})):
        yield finding(name, description, build(project({"common": {"files": {"meta/meta.json": pretty(meta)}}})),
                      [(15, "common")])

    yield refused("directory-entry", "An explicit directory", with_entry("x-a/", b""), 4)
    yield refused("parent-path", "A .. part", with_entry("x-a/../b"), 1)
    yield refused("backslash", "A backslash", with_entry("x-a\\b"), 1)
    yield refused("reserved-name", "A Windows device name", with_entry("x-a/nul.txt"), 1)
    yield refused("trailing-dot", "A part ending in a dot", with_entry("x-a/b."), 1)
    yield refused("name-without-utf8-flag", "A non-ASCII name without the flag", with_entry("x-a/\u00e9", flags=0), 1)
    twice = project()
    twice["x-a/File"] = b"1"
    twice["x-a/file"] = b"2"
    yield refused("duplicate-name", "Names differing only in case", build(twice), 2)
    yield refused("outside-roots", "A file at the top level", with_entry("readme.txt"), 9)
    yield refused("no-project-json", "project.json is missing", zip_bytes(seal_entries({"x-a/b": b"1"})), 9)
    yield refused("no-integrity", "integrity.json is missing", zip_bytes(good[:-1]), 10)
    yield refused("wrong-digest", "A listed hash differs", zip_bytes(seal_entries(base, wrong=("project.json",))), 10)
    extra = project()
    extra["x-a/b"] = b"1"
    yield refused("unlisted-entry", "An entry that is not listed",
                  zip_bytes(seal_entries(extra, skip_listing=("x-a/b",))), 10)
    yield refused("newer-major", "format_version 2.0.0", build(project(record={"format_version": "2.0.0"})), 13)
    yield refused("newer-schema", "project.json schema 2", build(project(record={"schema": 2})), 13)
    yield refused("newer-container", "container_version 2.0", build(project(record={"container_version": "2.0"})), 13)
    broken = project()
    broken["project.json"] = b"{\n"
    yield refused("project-not-json", "project.json is not JSON", build(broken), 15)
    yield refused("bad-format-version", "format_version is not a version",
                  build(project(record={"format_version": "one"})), 15)

    one = {"cnc": {"files": {"a.txt": b"a\n"}}}
    yield finding("branch-record-missing", "A branch without branch.json",
                  build(project({"cnc": {"files": {"a.txt": b"a\n"}, "no_record": True}})), [(15, "cnc")])
    yield finding("branch-hash", "The record states another hash", build(project(
        {"cnc": {"files": {"a.txt": b"a\n"}, "record": {"content_hash": "2" * 64}}})), [(16, "cnc")])
    yield finding("branch-folder", "The record names another branch", build(project(
        {"cnc": {"files": {"a.txt": b"a\n"}, "record": {"branch": "laser"}}})), [(15, "cnc")])
    yield finding("not-in-index", "A branch missing from project.json", build(project(one, drop_index=("cnc",))),
                  [(15, "cnc")])
    yield finding("dangling-reference", "A reference to a branch that is not there",
                  build(project({"cad": cad_branch()})), [(18, "cad")])
    yield finding("branch-schema", "branch.json schema 2", build(project(
        {"cnc": {"files": {"a.txt": b"a\n"}, "record": {"schema": 2}}})), [(24, "cnc")])
    yield finding("bad-meta", "A title without English", build(project(
        {"common": {"files": {"meta/meta.json": pretty({"title": {"es": "x"}})}}})), [(15, "common")])
    yield finding("bad-document-index", "A document that is not there", build(project(
        {"docs/project": {"files": {"index.json": pretty(
            {"documents": [{"path": "no.md", "kind": "markdown", "title": {"en": "x"}}]})}}})), [(15, "docs/project")])
    yield finding("plain-text-title", "A title that is not a text by language", build(project(
        {"docs/project": {"files": {"a.md": b"a\n", "index.json": pretty(
            {"documents": [{"path": "a.md", "kind": "markdown", "title": "x"}]})}}})), [(15, "docs/project")])
    yield finding("attachments-without-index", "attachments without index.json", build(project(
        {"attachments": {"files": {"other": b"1"}}})), [(15, "attachments")])
    yield finding("bad-origin-report", "The report does not match the original",
                  build(project(origin_branch(size_error=1))), [(15, "pcb")])
    yield finding("translation-same-language", "A translation into the language of its original", docs_of(
        [{"path": "a.md", "kind": "markdown", "title": {"en": "A"}, "lang": "en"},
         {"path": "b.md", "kind": "markdown", "title": {"en": "B"}, "lang": "en", "translation_of": "a.md"}],
        ["a.md", "b.md"]), [(15, "docs/project")])
    yield finding("translation-of-itself", "A document that translates itself", docs_of(
        [{"path": "a.md", "kind": "markdown", "title": {"en": "A"}, "translation_of": "a.md"}], ["a.md"]),
        [(15, "docs/project")])
    yield finding("attachments-newer-schema", "An attachment index of schema 2",
                  attachment_index(index={"schema": 2}), [(15, "attachments")])
    yield finding("danger-not-a-text", "danger that is not a word", attachment_index(danger=True),
                  [(15, "attachments")])
    yield finding("unknown-algorithm-required", "A required signature of an algorithm nobody has", other_algorithm(),
                  [(22, "cnc")], pubkey=True, require_signed=["cnc"])
    yield finding("broken-signature", "A record changed after signing", build(project(
        one, sign=("cnc",), after_sign={"cnc": {"later": 1}})), [(21, "cnc")], pubkey=True)
    yield finding("signature-required", "A required signature is missing", build(project(one)),
                  [(22, "cnc")], require_signed=["cnc"])
    yield finding("project-signature-required", "No project signature", build(project(one)),
                  [(22, None)], require_project=True)


def parts_needed(blob, opened, findings, options):
    """The fewest parts of chapter 11.1 that give the listed result."""
    keys = {KEY_ID: PUBLIC} if options.get("pubkey") else {}
    for count in range(len(validate.PARTS) + 1):
        for parts in itertools.combinations(validate.PARTS, count):
            try:
                found = validate.open_project(blob, keys, options.get("require_signed", ()),
                                              options.get("require_project", False), parts)
                result = "ok", {tuple(item) for item in found}
            except validate.Refused as error:
                result = error.code, set()
            if result == (opened, {tuple(item) for item in findings}):
                return list(parts)
    raise ValueError("no parts give the result listed")


def main():
    for group in ("valid", "invalid", "writing"):
        shutil.rmtree(os.path.join(ROOT, group), ignore_errors=True)
        os.makedirs(os.path.join(ROOT, group))
    with open(os.path.join(ROOT, "test-key.pub"), "w", encoding="ascii", newline="\n") as handle:
        handle.write("eh3d-ed25519-public-v1\n%s\n" % PUBLIC.hex())
    listing = []
    for group, name, description, blob, opened, findings, options in vectors():
        path = "%s/%s.eh3d" % (group, name)
        with open(os.path.join(ROOT, path), "wb") as handle:
            handle.write(blob)
        entry = {"file": path, "description": description, "open": opened, "findings": findings,
                 "sha256": canonical.sha256(blob)}
        entry["parts"] = parts_needed(blob, opened, findings, options)
        if options:
            entry["options"] = options
        listing.append(entry)
    with open(os.path.join(ROOT, "vectors.json"), "w", encoding="utf-8", newline="\n") as handle:
        json.dump({"specification": "1.2", "vectors": listing}, handle, indent=1)
        handle.write("\n")
    with open(os.path.join(ROOT, "encryption.json"), "w", encoding="utf-8", newline="\n") as handle:
        json.dump({"specification": "1.2", "cases": encryption_cases(), "password_cases": password_cases(),
                   "record_cases": record_cases()}, handle, indent=1)
        handle.write("\n")
    with open(os.path.join(ROOT, "signatures.json"), "w", encoding="utf-8", newline="\n") as handle:
        json.dump({"specification": "1.2", "cases": signature_cases()}, handle, indent=1)
        handle.write("\n")
    files, cases = writing_files()
    for path, blob in files.items():
        with open(os.path.join(ROOT, path), "wb") as handle:
            handle.write(blob)
    with open(os.path.join(ROOT, "writing.json"), "w", encoding="utf-8", newline="\n") as handle:
        json.dump({"specification": "1.2", "cases": cases}, handle, indent=1)
        handle.write("\n")
    print("%d vectors and %d writing cases written" % (len(listing), len(cases)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
