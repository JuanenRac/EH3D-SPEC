# EH3D-SPEC - tools/validate.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
"""A small checker of .eh3d files following the specification (stdlib only).

usage: validate.py FILE [--require-signed BRANCH[,BRANCH]]
                   [--require-project-signature] [--pubkey KEY.pub]... [--json]
                   [--parts PART[,PART]]

Exit 0 when the file opens without errors, 2 when not or on a usage error.
With --json the answer is one JSON object (chapter 11.4). The parts are those of chapter 11.1:
shared, manufacture, signatures and encryption; `core` alone applies none of them. All are applied by default.
It does not decrypt branches and does not check the content of program files.
"""
import functools
import json
import os
import re
import struct
import sys
import unicodedata
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import branch_crypto
import canonical
import ed25519
import schema_check

MIB = 1024 * 1024
MAX_ENTRIES = 50000
MAX_TOTAL = 4 * 1024 * MIB - 1
MAX_RECORD = 16 * MIB
MAX_INTEGRITY = 64 * MIB
MAX_AUDIT = 64 * MIB
MAX_DIRECTORY = 64 * MIB
MAX_DEPTH = 128
MAX_PREVIEW = 2 * MIB
SPECIFICATION = "1.2"
WARNINGS = {19, 27, 28, 29, 30, 31, 32, 33}
PARTS = ("shared", "manufacture", "signatures", "encryption")
SHARED = ("common", "docs/project", "attachments")
FABRICATION = ("code", "firmware", "assembly", "test", "product")
BIG_ROOTS = ("cad/", "3dp/", "cnc/", "pnp/", "laser/", "manufacturing/")
SEGMENT = r"[a-z0-9](?:[a-z0-9-]{0,30}[a-z0-9])?"
LANGUAGES = {"en", "es", "de", "fr", "it", "ja", "zh", "pt-PT"}
KINDS = {"md": "markdown", "pdf": "pdf", "png": "image", "jpg": "image", "jpeg": "image",
         "webp": "image", "svg": "image", "txt": "text", "json": "report"}
RECORD = re.compile(r"project\.json|common/meta/meta\.json|attachments/index\.json|docs/%s/index\.json|"
                    r"(docs/%s|(?!x-|docs/|audit/)%s)/(branch\.json|origin/report\.json)|common/release\.json|"
                    r"(code/code|firmware/firmware|assembly/assembly|test/test|product/product)\.json|"
                    r"production/lots/%s/lot\.json" % (SEGMENT, SEGMENT, SEGMENT, SEGMENT))
RESERVED = {"con", "prn", "aux", "nul", "conin$", "conout$"}
RESERVED |= {base + digit for base in ("com", "lpt") for digit in "123456789\u00b9\u00b2\u00b3"}
HEX64 = re.compile(r"[0-9a-f]{64}")
VERSION = r"[0-9]{1,9}\.[0-9]{1,9}"
# characters that Windows does not take in a name, and those that hide or turn round what a person reads
UNSEEN = "\u00ad\u061c\u115f\u1160\u180e\u200b\u200e\u200f\u2028-\u202e\u2060-\u2069\u3164\ufeff\uffa0\U000e0000-\U000e007f"
AWKWARD = re.compile("[<>\"|?*%s]" % UNSEEN)
# the same for the name of an attachment, which has no folder and is what the person sees and takes out
UNSAFE = re.compile("[<>:\"|?*,;\u200c\u200d%s]" % UNSEEN)
PICTURES = {"png": lambda b: b.startswith(b"\x89PNG\r\n\x1a\n"),
            "jpg": lambda b: b.startswith(b"\xff\xd8\xff"),
            "webp": lambda b: b[:4] == b"RIFF" and b[8:12] == b"WEBP"}
PICTURES["jpeg"] = PICTURES["jpg"]


class Refused(Exception):
    def __init__(self, number, detail):
        super().__init__(detail)
        self.code = "EH3D-PKG-%03d" % number


def check_name(name):
    bad = not name or name.startswith("/") or name.endswith("/") or "\\" in name or ":" in name
    bad = bad or any(unicodedata.category(c) == "Cc" for c in name)
    bad = bad or len(name.encode("utf-8")) > 240 or unicodedata.normalize("NFC", name) != name
    for part in name.split("/"):
        bad = bad or part in ("", ".", "..") or part.endswith((".", " "))
        bad = bad or part.split(".")[0].rstrip().lower() in RESERVED
    if bad:
        raise Refused(1, "invalid entry name %r" % name)


def folded(name):
    return unicodedata.normalize("NFC", name).lower()


def awkward_names(names):
    """The names that cannot be taken out as they are on every system (chapter 1.5)."""
    folders = set()
    for name in names:
        parts = folded(name).split("/")
        folders.update("/".join(parts[:count]) for count in range(1, len(parts)))
    return [name for name in names if AWKWARD.search(name) or folded(name) in folders]


def safe_file_name(name):
    """The name a writer gives to an attachment (chapter 3.4)."""
    return not (UNSAFE.search(name) or any(unicodedata.category(c) == "Cc" for c in name)
                or name.startswith(("-", ".")) or name != name.strip() or name.endswith(".")
                or name.split(".")[0].rstrip().lower() in RESERVED | {"com0", "lpt0"})


def entry_limit(name):
    if RECORD.fullmatch(name):
        return MAX_RECORD
    if name == "integrity.json":
        return MAX_INTEGRITY
    if name == "audit/log.jsonl":
        return MAX_AUDIT
    return 1024 * MIB if name.startswith(BIG_ROOTS) else 256 * MIB


def has_zip64(extra):
    """True when the extra field of a header, central or local, holds one of ZIP64."""
    at = 0
    while at + 4 <= len(extra):
        tag, length = struct.unpack("<2H", extra[at:at + 4])
        if tag == 1:
            return True
        at += 4 + length
    return False


def read_zip(blob, followed=None):
    """Return {name: bytes} of an archive, applying the container rules.

    The list `followed` gets the names of the entries with bytes after the end of their compressed data.
    """
    if len(blob) < 22:
        raise Refused(7, "too short")
    # the end record is the last one whose comment reaches exactly the end of the file: a comment
    # may hold bytes that look like another one
    lowest = max(0, len(blob) - 22 - 65535)
    end = blob.rfind(b"PK\x05\x06", lowest)
    while end >= 0 and not (end + 22 <= len(blob)
                            and end + 22 + int.from_bytes(blob[end + 20:end + 22], "little") == len(blob)):
        end = blob.rfind(b"PK\x05\x06", lowest, end + 3)
    if end < 0:
        raise Refused(7, "no end record, or data after the end of the archive")
    disk, cd_disk, here, count, cd_size, cd_offset = struct.unpack("<4H2I", blob[end + 4:end + 20])
    if disk or cd_disk or here != count:
        raise Refused(7, "several disks")
    if count == 0xFFFF or cd_size == 0xFFFFFFFF or cd_offset == 0xFFFFFFFF or blob[end - 20:end - 16] == b"PK\x06\x07":
        raise Refused(5, "zip64")
    if cd_offset + cd_size != end:
        raise Refused(7, "central directory misplaced")
    if count > MAX_ENTRIES:
        raise Refused(11, "too many entries")
    if cd_size > MAX_DIRECTORY:
        raise Refused(11, "central directory too large")
    entries, seen, total, position = [], set(), 0, cd_offset
    for _ in range(count):
        if position + 46 > end or blob[position:position + 4] != b"PK\x01\x02":
            raise Refused(7, "bad central record")
        (made_by, _need, flags, method, _time, _date, crc, packed, size, name_len, extra_len,
         comment_len, _disk, _internal, external, local) = struct.unpack("<6H3I5H2I", blob[position + 4:position + 46])
        raw = blob[position + 46:position + 46 + name_len]
        extra = blob[position + 46 + name_len:position + 46 + name_len + extra_len]
        position += 46 + name_len + extra_len + comment_len
        try:
            name = raw.decode("utf-8")
        except UnicodeDecodeError:
            raise Refused(1, "name is not UTF-8")
        if not raw.isascii() and not flags & 0x0800:
            raise Refused(1, "non-ASCII name without the UTF-8 flag")
        if has_zip64(extra):
            raise Refused(5, "zip64 extra field")
        if flags & 0x0041:
            raise Refused(6, "encrypted entry")
        if method != 8:
            raise Refused(6, "compression method %d" % method)
        if flags & ~0x0808:
            raise Refused(8, "general purpose flags %#x" % flags)
        if made_by >> 8 == 3 and (external >> 16) & 0o170000 not in (0, 0o100000, 0o040000):
            raise Refused(3, "link or special entry")
        is_dir = external & 0x10 or (made_by >> 8 == 3 and (external >> 16) & 0o170000 == 0o040000)
        if name.endswith("/") or is_dir:
            raise Refused(4, "directory entry")
        check_name(name)
        key = folded(name)
        if key in seen:
            raise Refused(2, "duplicate name %r" % name)
        seen.add(key)
        total += size
        if size > entry_limit(name) or total > MAX_TOTAL:
            raise Refused(11, "size limit")
        if local >= cd_offset:
            raise Refused(7, "local header offset")
        entries.append((name, raw, local, packed, size, crc, flags, method))
    if position != end:
        raise Refused(7, "central directory size")
    # every local record is checked, and none overlaps another, before anything is inflated
    spans = [local_record(blob, entry, cd_offset) for entry in entries]
    reached = 0
    for local, _start, stop in sorted(spans):
        if local < reached:
            raise Refused(7, "entries overlap")
        reached = stop
    files = {}
    for (name, _raw, _local, packed, size, crc, _flags, _method), (_, start, _stop) in zip(entries, spans):
        inflater = zlib.decompressobj(-15)
        try:
            data = inflater.decompress(blob[start:start + packed], size + 1)
        except zlib.error as error:
            raise Refused(7, str(error))
        if len(data) != size or not inflater.eof or zlib.crc32(data) != crc:
            raise Refused(7, "size or CRC of %r" % name)
        if inflater.unused_data and followed is not None:
            followed.append(name)
        files[name] = data
    return files


def local_record(blob, entry, cd_offset):
    """Check the local header of an entry; return (first byte, start of the data, end of the record)."""
    name, raw, local, packed, size, crc, flags, method = entry
    if local + 30 > cd_offset or blob[local:local + 4] != b"PK\x03\x04":
        raise Refused(7, "bad local header")
    (_need, own_flags, own_method, _time, _date, own_crc, own_packed, own_size, name_len,
     extra_len) = struct.unpack("<5H3I2H", blob[local + 4:local + 30])
    if blob[local + 30:local + 30 + name_len] != raw:
        raise Refused(7, "the local header of %r has another name" % name)
    start = local + 30 + name_len + extra_len
    if has_zip64(blob[local + 30 + name_len:start]):
        raise Refused(5, "zip64 extra field in the local header of %r" % name)
    stop = start + packed
    central, own = (crc, packed, size), (own_crc, own_packed, own_size)
    descriptor = flags & 0x0008
    if (own_flags, own_method) != (flags, method) or (own != central and not (descriptor and own == (0, 0, 0))):
        raise Refused(7, "the local header of %r says something else" % name)
    if descriptor:
        fields = struct.pack("<3I", *central)
        if blob[stop:stop + 16] == b"PK\x07\x08" + fields:
            stop += 16
        elif blob[stop:stop + 12] == fields:
            stop += 12
        else:
            raise Refused(7, "the data descriptor of %r says something else" % name)
    if stop > cd_offset:
        raise Refused(7, "the data of %r runs into the central directory" % name)
    return local, start, stop


def _members(pairs):
    record = dict(pairs)
    if len(record) != len(pairs):
        raise ValueError("a member name twice")
    return record


def _float(text):
    value = float(text)
    if value in (float("inf"), float("-inf")):
        raise ValueError("number out of range")
    return value


def _integer(text):
    value = int(text)
    try:
        float(value)
    except OverflowError:
        raise ValueError("number out of range")
    return value


def _constant(word):
    raise ValueError(word)


def parse_json(blob):
    """A JSON record, read as chapter 1.4 asks; ValueError when it is not one."""
    try:
        value = json.loads(blob.decode("utf-8"), parse_constant=_constant, parse_float=_float,
                           parse_int=_integer, object_pairs_hook=_members)
    except RecursionError:
        raise ValueError("nested too deeply")
    pending = [(value, 1)]
    while pending:
        item, depth = pending.pop()
        if isinstance(item, str):
            if any("\ud800" <= c <= "\udfff" for c in item):
                raise ValueError("half of a surrogate pair")
        elif isinstance(item, (dict, list)):
            if depth > MAX_DEPTH:
                raise ValueError("nested too deeply")
            if isinstance(item, dict):
                pending += [(key, depth) for key in item]
                item = item.values()
            pending += [(inner, depth + 1) for inner in item]
    return value


def classify(name):
    """Return (branch or None, name inside), or raise 009."""
    root, _, rest = name.partition("/")
    if name in ("project.json", "integrity.json"):
        return None, name
    if rest:
        if root == "audit":
            return None, name
        if root == "docs":
            sub, _, inner = rest.partition("/")
            if inner and re.fullmatch(SEGMENT, sub):
                return "docs/" + sub, inner
        elif re.fullmatch(SEGMENT, root):
            return root, rest
    raise Refused(9, "entry outside the allowed roots: %r" % name)


def require(condition):
    if not condition:
        raise ValueError("record shape")


def strings(record, *keys):
    require(isinstance(record, dict))
    for key in keys:
        require(isinstance(record.get(key), str))


def number(value):
    """An unsigned integer of the records: a boolean or a float is not one."""
    require(type(value) is int and 0 <= value <= 0xFFFFFFFF)


def optional_string(record, key):
    require(record.get(key) is None or isinstance(record[key], str))


def check_optional_members(record):
    if record.get("seal") is not None:
        strings(record["seal"], "by", "at")
        optional_string(record["seal"], "reason")
    if record.get("signature") is not None:
        strings(record["signature"], "algorithm", "key_id", "value")


def project_record(record):
    strings(record, "format_version", "container_version", "id", "name", "units")
    require(1 <= len(record["id"]) <= 128 and record["name"])
    number(record.get("schema", 1))
    optional_string(record, "created")
    optional_string(record, "modified")
    require(isinstance(record.get("branches"), list))
    for item in record["branches"]:
        strings(item, "id", "app", "format", "app_version", "content_hash")
    check_optional_members(record)


def branch_record(blob):
    record = parse_json(blob)
    strings(record, "branch", "app", "format", "app_version", "content_hash")
    number(record.get("schema", 1))
    require(isinstance(record.get("depends", []), list))
    for item in record.get("depends", []):
        strings(item, "branch", "hash", "format", "artifact")
        number(item.get("artifact_version"))
        uses = item.get("uses", [])
        require(isinstance(uses, list) and all(isinstance(name, str) for name in uses))
    check_optional_members(record)
    if record.get("encryption") is not None:
        strings(record["encryption"], "algorithm", "key_id")
    return record


def check_integrity(files):
    try:
        record = parse_json(files["integrity.json"])
        require(record["algorithm"] == "sha256")
        listed = record["files"]
        require("integrity.json" not in listed and set(listed) == set(files) - {"integrity.json"})
        for name, item in listed.items():
            require(type(item["size"]) is int and item["size"] == len(files[name]))
            require(item["sha256"] == canonical.sha256(files[name]))
    except (ValueError, KeyError, TypeError, AttributeError):
        raise Refused(10, "integrity record missing, incomplete or different")


@functools.lru_cache(maxsize=None)
def schema(name):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "schemas", name + ".schema.json")
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def fits(name, record):
    """The shape of an optional record is that of its schema; its `schema` member is not negative."""
    require(not schema_check.errors(schema(name), record))
    if "schema" in record:
        number(record["schema"])


def fits_only(name, record):
    """The shape of a line or a document that has no `schema` member of this specification."""
    require(not schema_check.errors(schema(name), record))


def localized(value):
    require(isinstance(value, dict))
    require(not value or "en" in value)
    for language, item in value.items():
        require(isinstance(item, str))
        # a language of a later version is ignored
        if language in LANGUAGES:
            require(not any(unicodedata.category(c) == "Cc" and c != "\n" for c in item))


def web_address(value, limit=2048):
    """An address of chapter 3; the limit is in characters, as in the schemas."""
    require(isinstance(value, str) and value.startswith(("http://", "https://")))
    require(limit is None or len(value) <= limit)
    require(not any(c.isspace() or unicodedata.category(c) == "Cc" for c in value))


def attachment_address(value):
    """An address of an attachment: at most 2048 bytes, and no user or password in its host part (chapter 3.4)."""
    web_address(value, None)
    require(len(value.encode("utf-8")) <= 2048)
    require("@" not in re.split("[/?#]", value.split("//", 1)[1], maxsplit=1)[0])


def check_meta(files):
    record = parse_json(files["meta/meta.json"])
    # a preview that cannot be used is taken as absent and has its own warning
    fits("meta", {key: value for key, value in record.items() if key != "preview"})
    for key in ("title", "description"):
        if key in record:
            localized(record[key])
    for author in record.get("authors", []):
        require(author["name"].strip())
    licence = record.get("license")
    require(licence is None or re.fullmatch(r"[A-Za-z0-9 .+()-]{1,128}", licence))
    for link in record.get("links", []):
        strings(link, "url")
        localized(link["title"])
        web_address(link["url"], None)


def preview_is_usable(files):
    """False when `common/meta/meta.json` names a preview that is not a picture of the file (chapter 3.1)."""
    try:
        preview = parse_json(files["meta/meta.json"]).get("preview")
        if preview is None:
            return True
        picture = files[preview]
        return (preview.startswith("preview/") and len(picture) <= MAX_PREVIEW
                and PICTURES[preview.rsplit(".", 1)[-1].lower()](picture))
    except (KeyError, TypeError, AttributeError, ValueError):
        return False


def attachment_names_are_safe(files):
    try:
        return all(safe_file_name(item["name"]) for item in parse_json(files["index.json"])["attachments"])
    except (KeyError, TypeError, AttributeError, ValueError):
        return True  # an index that cannot be read is 015


def attachment_parts(files, digest):
    return sorted(name for name in files if name.startswith("blobs/%s/" % digest))


def attachments_are_their_own(files):
    """False when an identifier is not that of the content in parts, or of the address of a link (chapter 3.4)."""
    for item in parse_json(files["index.json"])["attachments"]:
        if item["storage"] == "link":
            held = [item["url"].encode("utf-8")]
        else:
            held = [files[name] for name in attachment_parts(files, item["sha256"])]
        if canonical.sha256(b"".join(held)) != item["sha256"]:
            return False
    return True


def check_doc_index(files):
    record = parse_json(files["index.json"])
    fits("doc-index", record)
    documents = {}
    for item in record["documents"]:
        strings(item, "path", "kind")
        path = item["path"]
        require(path in files and path not in documents)
        localized(item["title"])
        require(item.get("lang") is None or isinstance(item["lang"], str))
        if item["kind"] in KINDS.values():
            require(KINDS.get(path.rsplit(".", 1)[-1].lower()) == item["kind"])
        documents[path] = item
    for item in documents.values():
        source = item.get("translation_of")
        if source is not None:
            require(source in documents and source != item["path"])
            require(item.get("lang") is None or documents[source].get("lang") != item["lang"])


def check_attachments(files):
    record = parse_json(files["index.json"])
    fits("attachment-index", record)
    seen = set()
    require(type(record.get("schema", 1)) is int and record.get("schema", 1) == 1)
    require(isinstance(record["attachments"], list) and len(record["attachments"]) <= 10000)
    for item in record["attachments"]:
        strings(item, "sha256", "name", "kind", "storage")
        digest, name = item["sha256"], item["name"]
        require(HEX64.fullmatch(digest) and digest not in seen)
        seen.add(digest)
        localized(item.get("title", {}))
        for key in ("danger", "added"):
            require(item.get(key) is None or isinstance(item[key], str))
        require("/" not in name and "\\" not in name and name not in ("", ".", "..") and len(name.encode()) <= 150)
        if item["storage"] == "link" or item.get("url") is not None:
            attachment_address(item.get("url"))
        if item["storage"] != "link":
            require(item["storage"] == "inside" and isinstance(item.get("size"), int))
            parts = attachment_parts(files, digest)
            require(parts == ["blobs/%s/%05d" % (digest, i) for i in range(len(parts))] and parts)
            require(sum(len(files[n]) for n in parts) == item["size"])
            # in several parts it is the warning of attachments_are_their_own
            require(len(parts) > 1 or canonical.sha256(files[parts[0]]) == digest)
        links = item.get("components", [])
        require(isinstance(links, list) and len(links) <= 10000 and all(isinstance(link, dict) for link in links))
        for link in links:
            named = [k for k in ("reference", "value", "part_number") if k in link]
            unknown = set(link) - {"reference", "value", "part_number", "manufacturer"}
            require(len(named) == 1 or (not named and unknown))
            require("manufacturer" not in link or "part_number" in link)
            for key in named:
                require(isinstance(link[key], str) and 0 < len(link[key].encode()) <= 256)


def check_report(files):
    record = parse_json(files["origin/report.json"])
    fits("conversion-report", record)
    source, converter = record["source"], record["converter"]
    strings(source, "format", "name", "sha256")
    strings(converter, "name", "version")
    require(isinstance(source.get("size"), int) and source["size"] >= 0)
    require(source["name"] and converter["name"] and HEX64.fullmatch(source["sha256"]))
    for key in ("read", "not_read", "export_losses"):
        for item in record.get(key, []):
            strings(item, "item")
            require(isinstance(item.get("count"), int) and item["count"] >= 0)
    original = record.get("original")
    if original is not None:
        require(original.startswith("origin/") and original in files)
        require(len(files[original]) == source["size"])
        require(canonical.sha256(files[original]) == source["sha256"])


def unique(items):
    """The items of a list by their `id`, which appears once."""
    found = {}
    for item in items:
        require(item["id"] not in found)
        found[item["id"]] = item
    return found


def check_code(files):
    record = parse_json(files["code.json"])
    fits("code", record)
    unique(record["projects"])


def check_firmware(files):
    record = parse_json(files["firmware.json"])
    fits("firmware", record)
    for target in unique(record["targets"]).values():
        images = unique(target["images"])
        for image in images.values():
            data = files[image["file"]]
            require(len(data) == image["size"] and canonical.sha256(data) == image["sha256"])
            require(image["kind"] != "bin" or "address" in image)
        for step in target["steps"]:
            if step["kind"] in ("write", "verify"):
                require(step["image"] in images)
            elif step["kind"] == "fuse":
                require(step.get("name") and isinstance(step.get("value"), str))
            elif step["kind"] == "provision":
                require(step.get("name") and "value" not in step)


def check_assembly(files):
    record = parse_json(files["assembly.json"])
    fits("assembly", record)
    parts = unique(record["parts"])
    require(all(part.get("file") is None or part["file"] in files for part in parts.values()))
    for step in unique(record["steps"]).values():
        localized(step["title"])
        localized(step.get("text", {}))
        require(all(used["id"] in parts for used in step.get("parts", [])))
        require(all(name in files for name in step.get("media", [])))


def check_test(files):
    record = parse_json(files["test.json"])
    fits("test", record)
    instruments = unique(record.get("instruments", []))
    for step in unique(record["steps"]).values():
        localized(step["title"])
        require("instrument" not in step or step["instrument"] in instruments)
        require("min" not in step or "max" not in step or step["min"] <= step["max"])


def check_product(files):
    record = parse_json(files["product.json"])
    fits("product", record)
    variants = unique(record["variants"])
    for variant in variants.values():
        localized(variant["name"])
    for key in ("labels", "packaging"):
        for item in unique(record.get(key, [])).values():
            require(item["file"] in files and ("variant" not in item or item["variant"] in variants))
    for item in record.get("declarations", []):
        require(item["file"] in files)
    for item in record.get("manuals", []):
        require(("path" in item) != ("url" in item))
        if "url" in item:
            web_address(item["url"])
        else:
            require(item["path"].startswith("docs/"))
    if "support" in record:
        web_address(record["support"]["url"])


def check_inventory(files):
    fits_only("inventory", parse_json(files["inventory.cdx.json"]))


def lines(blob):
    require(not blob or blob.endswith(b"\n"))
    return [parse_json(line) for line in blob.split(b"\n")[:-1]]


def lot_folders(content):
    lots = {}
    for name, blob in content.items():
        parts = name.split("/", 2)
        if parts[0] == "lots" and len(parts) == 3:
            lots.setdefault(parts[1], {})[parts[2]] = blob
    return lots


def check_lot(lot, files, project_id):
    require(re.fullmatch(SEGMENT, lot))
    record = parse_json(files["lot.json"])
    fits("production-lot", record)
    require(record["lot"] == lot and record["project_id"] == project_id)
    serials = set()
    for unit in lines(files.get("units.jsonl", b"")):
        fits_only("production-unit", unit)
        require(unit["serial"] not in serials)
        serials.add(unit["serial"])
    for issue in lines(files.get("issues.jsonl", b"")):
        fits_only("production-issue", issue)


def lot_signature_status(lot, files, project_id, keys):
    try:
        signature = parse_json(files["signature.json"])
        strings(signature, "algorithm", "key_id", "value")
    except (ValueError, TypeError, KeyError):
        return "invalid"
    rows = [[name, len(files[name]), canonical.sha256(files[name])]
            for name in sorted(files, key=lambda n: n.encode("utf-8")) if name != "signature.json"]
    record = {"files": rows, "lot": lot, "project_id": project_id, "signature": signature}
    return signature_status(record, "eh3d-lot-signature-v1", keys)


def check_release(files, project_id, branches):
    record = parse_json(files["release.json"])
    fits("release", record)
    require(record["project_id"] == project_id)
    require(all(item["id"] in branches for item in record["source"]["branches"] if item["included"]))
    if record["profile"] != "developer":
        # editable sources leave only when the person marked them for this export (chapter 10.5)
        present = {word for word in ("code", "cad") if word in branches or "docs/" + word in branches}
        if any(name.startswith("origin/") for content in branches.values() for name in content):
            present.add("origin")
        require(present <= set(record.get("marked", [])))


def elf_is_clean(data):
    """True when an ELF image holds no symbol table and no debug section; ValueError when unreadable."""
    require(len(data) >= 52 and data[:4] == b"\x7fELF" and data[4] in (1, 2) and data[5] in (1, 2))
    order = "<" if data[5] == 1 else ">"
    wide = data[4] == 2

    def read(kind, at):
        require(at + struct.calcsize(order + kind) <= len(data))
        return struct.unpack_from(order + kind, data, at)

    table = read("Q" if wide else "I", 40 if wide else 32)[0]
    width, count, names = read("3H", 58 if wide else 46)
    if not table:
        return True
    # extended numbering (count 0) is not read, so such an image cannot be shown to be clean
    require(width >= (64 if wide else 40) and 0 < count and names < count and table + width * count <= len(data))
    sections = []
    for number_ in range(count):
        at = table + number_ * width
        name, kind = read("2I", at)
        offset, length = read("2Q", at + 24) if wide else read("2I", at + 16)
        sections.append((name, kind, offset, length))
    _, _, offset, length = sections[names]
    require(offset + length <= len(data))
    text = data[offset:offset + length]
    for name, kind, _offset, _length in sections:
        if kind == 2 or text.startswith((b".debug", b".zdebug", b".stab", b".gnu.debug", b".gnu_debug"), name):
            return False
    return True


def check_clean_images(files):
    """In a package, an ELF image left without its symbols and debug sections (chapter 10.4)."""
    for target in parse_json(files["firmware.json"])["targets"]:
        for image in target["images"]:
            data = files[image["file"]]
            if image["kind"] == "elf" or data.startswith(b"\x7fELF"):
                require(elf_is_clean(data))


def disagreements(branches, records):
    """The branches of manufacture whose sound records say things that cannot all be true (chapter 10.8)."""
    def held(branch):
        content, record = branches.get(branch, {}), records.get(branch)
        if branch + ".json" not in content or record.get("encryption") is not None:
            return None
        return parse_json(content[branch + ".json"])

    found = set()
    firmware, plan, product = held("firmware"), held("test"), held("product")
    images = None if firmware is None else {
        (target["id"], image["id"]): image["sha256"] for target in firmware["targets"] for image in target["images"]}
    steps = {} if plan is None else {step["id"]: step for step in plan["steps"]}
    if images is not None and any((step["firmware"]["target"], step["firmware"]["image"]) not in images
                                  for step in steps.values() if "firmware" in step):
        found.add("test")
    package = "release.json" in branches.get("common", {})
    for manual in (product or {}).get("manuals", []):
        # a package may leave the documents out (chapter 10.5)
        if "path" in manual and not package:
            folder, _, name = manual["path"].partition("/")[2].partition("/")
            if name not in branches.get("docs/" + folder, {}):
                found.add("product")
    production = records.get("production")
    if production is None or production.get("encryption") is not None:
        return found
    now = {branch: canonical.content_hash({name: data for name, data in branches[branch].items() if name != "branch.json"})
           for branch in ("firmware", "test") if branch in branches}
    for files in lot_folders(branches["production"]).values():
        built = parse_json(files["lot.json"]).get("built_from", {})
        same_images = images is not None and built.get("firmware") == now["firmware"]
        for unit in lines(files.get("units.jsonl", b"")):
            # the last thing done counts: a unit that was repaired is programmed and tested again
            written = {(item["target"], item["image"]): item for item in unit.get("programmed", [])}
            if same_images and any(images.get(key) != item["sha256"] for key, item in written.items()):
                found.add("production")
            if unit["result"] == "pass" and not all(item["verified"] for item in written.values()):
                found.add("production")
            test = unit.get("test")
            if plan is None:
                continue
            if test is None:
                same_plan = built.get("test", now["test"]) == now["test"]
            else:
                same_plan = (test["plan"], test["version"]) == (plan["plan"]["id"], plan["plan"]["version"])
            if same_plan and not unit_agrees(unit, steps):
                found.add("production")
    return found


def unit_agrees(unit, steps):
    """True when the results of a unit are possible under the steps of its plan."""
    last = {done["id"]: done for done in unit.get("test", {"steps": []})["steps"]}
    for name, done in last.items():
        if name not in steps:
            return False
        limits = [steps[name][key] for key in ("min", "max") if key in steps[name]]
        if done["pass"] and limits:
            value = done.get("value")
            if type(value) not in (int, float) or not (
                    steps[name].get("min", value) <= value <= steps[name].get("max", value)):
                return False
    needed = {name for name, step in steps.items() if step.get("required", True)}
    return unit["result"] != "pass" or all(name in last and last[name]["pass"] for name in needed)


def signature_status(record, label, keys):
    signature = record.get("signature")
    if signature is None:
        return "unsigned"
    if signature["algorithm"] != "ed25519":
        return "unknown"
    key = keys.get(signature["key_id"])
    if key is None:
        return "unknown"
    try:
        require(re.fullmatch(r"[0-9a-f]{128}", signature["value"]))
        good = ed25519.verify(key, canonical.signing_message(label, record), bytes.fromhex(signature["value"]))
    except (ValueError, RecursionError):
        good = False
    return "valid" if good else "invalid"


def extensions_match(stated, extensions):
    """True when the member `extensions` names every extension of the file as it is, and nothing else."""
    try:
        return type(stated) is list and len(stated) == len(extensions) and {
            item["id"]: item["content_hash"] for item in stated} == {
                name: canonical.content_hash(content) for name, content in extensions.items()}
    except (KeyError, TypeError):
        return False


def can_be_decrypted(encryption, content):
    """False when no password opens the branch with the encryption of this version (chapter 4.2)."""
    try:
        branch_crypto.parameters(encryption)
    except ValueError:
        return False
    return all(branch_crypto.is_stored_file(data) for name, data in content.items() if name != "branch.json")


def diagnose(files, project, keys, require_signed, require_project, parts):
    findings = set()
    shared, manufacture, judge, decrypts = (part in parts for part in PARTS)

    def note(number, branch):
        findings.add(("EH3D-PKG-%03d" % number, branch))

    branches, extensions = {}, {}
    for name, blob in files.items():
        branch, inner = classify(name)
        if branch is not None:
            (extensions if branch.startswith("x-") else branches).setdefault(branch, {})[inner] = blob
    for name in awkward_names(files):
        note(27, classify(name)[0])
    hashes = {b: canonical.content_hash({n: d for n, d in fs.items() if n != "branch.json"}) for b, fs in branches.items()}
    records = {}
    for branch, content in branches.items():
        try:
            records[branch] = branch_record(content["branch.json"])
        except (KeyError, ValueError, TypeError, AttributeError):
            records[branch] = None

    index = {item["id"]: item for item in project["branches"]}
    index_matches = set(index) == set(branches) and len(index) == len(project["branches"])
    for branch in branches:
        item = index.get(branch)
        if item is None:
            note(15, branch)
            continue
        if item["content_hash"] != hashes[branch]:
            note(16, branch)
            index_matches = False
        record = records[branch]
        if record and any(item[k] != record[k] for k in ("app", "format", "app_version")):
            note(15, branch)
    for branch in index:
        if branch not in branches:
            note(15, branch)

    for branch, content in branches.items():
        record = records[branch]
        if record is None:
            note(15, branch)
        else:
            if record.get("schema", 1) > 1:
                note(24, branch)
            elif record.get("schema", 1) == 0:
                note(15, branch)
            if record["branch"] != branch or not record["app"].strip() or not record["app_version"].strip():
                note(15, branch)
            if not re.fullmatch(VERSION, record["format"]):
                note(15, branch)
            if not HEX64.fullmatch(record["content_hash"]):
                note(15, branch)
            elif record["content_hash"] != hashes[branch]:
                note(16, branch)
            for item in record.get("depends", []):
                source = item["branch"]
                if not re.fullmatch("(docs/)?" + SEGMENT, source) or source in (branch, "docs", "audit"):
                    note(18, branch)
                elif not HEX64.fullmatch(item["hash"]) or not re.fullmatch(VERSION, item["format"]) or not item["artifact"]:
                    note(18, branch)
                elif source not in branches:
                    note(18, branch)
                elif item["hash"] != hashes[source]:
                    note(19, branch)
        if record is None or record.get("encryption") is None:
            checks = []
            if shared and branch == "common" and "meta/meta.json" in content:
                checks.append(check_meta)
                if not preview_is_usable(content):
                    note(30, branch)
            if shared and branch.startswith("docs/") and "index.json" in content:
                checks.append(check_doc_index)
            if shared and branch == "attachments":
                checks.append(check_attachments)
                if not attachment_names_are_safe(content):
                    note(27, branch)
            if shared and "origin/report.json" in content:
                checks.append(check_report)
            if manufacture and branch in FABRICATION and branch + ".json" in content:
                checks.append(globals()["check_" + branch])
            if manufacture and branch == "firmware" and "firmware.json" in content and "release.json" in branches.get("common", {}):
                checks.append(check_clean_images)
            if manufacture and branch in ("code", "firmware") and "inventory.cdx.json" in content:
                checks.append(check_inventory)
            if manufacture and branch == "common" and "release.json" in content:
                checks.append(lambda files: check_release(files, project["id"], branches))
            if manufacture and branch == "production":
                for lot, held in lot_folders(content).items():
                    checks.append(lambda _, lot=lot, held=held: check_lot(lot, held, project["id"]))
            for check in checks:
                try:
                    check(content)
                except (KeyError, ValueError, TypeError, AttributeError, IndexError):
                    note(15, branch)
            if shared and branch == "attachments" and ("EH3D-PKG-015", branch) not in findings:
                if not attachments_are_their_own(content):
                    note(32, branch)
        elif decrypts and not can_be_decrypted(record["encryption"], content):
            note(31, branch)
        if manufacture and judge and branch == "production" and (record is None or record.get("encryption") is None):
            # a lot has its own signature, which stays valid when the lot is copied into another file
            for lot, held in lot_folders(content).items():
                if "signature.json" in held and lot_signature_status(lot, held, project["id"], keys) == "invalid":
                    note(21, branch)
        if record is None:
            # nothing of a record that cannot be read is judged: 015 says it
            continue
        status = "unsigned"
        if judge and record.get("signature") is not None:
            if record["branch"] != branch or record["content_hash"] != hashes[branch]:
                status = "invalid"
            elif record.get("project_id") not in (None, project["id"]):
                status = "invalid"
            else:
                status = signature_status(record, "eh3d-branch-signature-v1", keys)
        if status == "invalid":
            note(21, branch)
        elif status != "valid" and branch in require_signed:
            note(22, branch)

    if manufacture and not any(code == "EH3D-PKG-015" for code, _ in findings):
        # only records that are sound on their own are compared with each other
        for branch in disagreements(branches, records):
            note(28, branch)

    signed = judge and project.get("signature") is not None
    status = signature_status(project, "eh3d-project-signature-v1", keys) if signed else "unsigned"
    records_match = all(
        item.get("record_hash") is None
        or ("branch.json" in branches.get(item["id"], {})
            and item["record_hash"] == canonical.sha256(branches[item["id"]]["branch.json"]))
        for item in project["branches"])
    if signed and not (index_matches and records_match):
        status = "invalid"
    stated = project.get("extensions")
    if signed and status != "invalid" and stated is not None and not extensions_match(stated, extensions):
        # a writer of 1.1 keeps the member without knowing it, so this is not a wrong signature
        note(29, None)
    if status == "invalid":
        note(21, None)
    elif status != "valid" and require_project:
        note(22, None)
    return findings


def open_project(blob, keys=None, require_signed=(), require_project=False, parts=PARTS):
    """Return the set of findings (code, branch), or raise Refused."""
    followed = []
    files = read_zip(blob, followed)
    if "integrity.json" not in files:
        raise Refused(10, "no integrity.json")
    if "project.json" not in files:
        raise Refused(9, "no project.json")
    try:
        project = parse_json(files["project.json"])
        require(isinstance(project, dict))
        version = re.fullmatch(r"([0-9]{1,9})\.([0-9]{1,9})\.([0-9]{1,9})", project["format_version"])
        require(version)
    except (KeyError, ValueError, TypeError):
        raise Refused(15, "project.json or its format_version")
    if int(version[1]) != 1:
        raise Refused(13, "format version " + version[0])
    try:
        project_record(project)
    except (ValueError, TypeError, KeyError):
        raise Refused(15, "project.json")
    if project.get("schema", 1) > 1:
        raise Refused(13, "record schema")
    container = re.fullmatch(r"([0-9]{1,9})\.([0-9]{1,9})", project["container_version"])
    if not container or int(container[1]) != 1:
        raise Refused(13, "container version")
    for name in files:
        classify(name)
    check_integrity(files)
    return diagnose(files, project, keys or {}, set(require_signed), require_project, parts) | {
        ("EH3D-PKG-033", classify(name)[0]) for name in followed}


def plain_output():
    """A name in any script can be printed, also on a console that does not have its letters."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")


def is_warning(code):
    return int(code[-3:]) in WARNINGS


def load_public_key(path):
    with open(path, "r", encoding="ascii") as handle:
        lines = handle.read(512).split()
    if len(lines) != 2 or lines[0] != "eh3d-ed25519-public-v1":
        raise ValueError("not a public key file")
    key = bytes.fromhex(lines[1])
    return "ed25519:" + canonical.sha256(key)[:32], key


def main(argv):
    path, keys, signed, project_signature, as_json, parts = None, {}, set(), False, False, PARTS
    plain_output()
    args = list(argv)
    try:
        while args:
            arg = args.pop(0)
            if arg == "--require-signed":
                signed.update(args.pop(0).split(","))
            elif arg == "--require-project-signature":
                project_signature = True
            elif arg == "--json":
                as_json = True
            elif arg == "--parts":
                parts = tuple(part for part in args.pop(0).split(",") if part != "core")
                if not set(parts) <= set(PARTS):
                    raise ValueError("the parts are core, " + ", ".join(PARTS))
            elif arg == "--pubkey":
                key_id, key = load_public_key(args.pop(0))
                keys[key_id] = key
            elif path is None and not arg.startswith("--"):
                path = arg
            else:
                raise ValueError("unknown argument " + arg)
        with open(path, "rb") as handle:
            blob = handle.read()
    except (ValueError, IndexError, TypeError, OSError) as error:
        print("usage error: %s" % error, file=sys.stderr)
        return 2
    try:
        findings = open_project(blob, keys, signed, project_signature, parts)
    except Refused as error:
        if as_json:
            print(json.dumps({"specification": SPECIFICATION, "open": error.code, "detail": str(error),
                              "findings": [], "pass": False}))
            return 2
        print("error %s: %s" % (error.code, error))
        print("VERIFY=FAIL")
        return 2
    ordered = sorted(findings, key=lambda f: (f[0], f[1] or ""))
    if as_json:
        passed = all(is_warning(code) for code, _ in ordered)
        print(json.dumps({"specification": SPECIFICATION, "open": "ok", "pass": passed, "findings": [
            {"code": code, "level": "warning" if is_warning(code) else "error", "branch": branch}
            for code, branch in ordered]}))
        return 0 if passed else 2
    errors = 0
    for code, branch in ordered:
        warning = is_warning(code)
        errors += not warning
        print("%s %s [%s]" % ("warning" if warning else "error", code, branch or "project"))
    print("VERIFY=FAIL" if errors else "VERIFY=PASS")
    return 2 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
