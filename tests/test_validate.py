# EH3D-SPEC - tests/test_validate.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
import glob
import io
import json
import os
import sys
import unittest
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import canonical  # noqa: E402
import ed25519  # noqa: E402
import make_vectors  # noqa: E402
import schema_check  # noqa: E402
import validate  # noqa: E402

VECTORS = os.path.join(ROOT, "vectors")
with open(os.path.join(VECTORS, "vectors.json"), encoding="utf-8") as handle:
    LIST = json.load(handle)["vectors"]

SCHEMA_OF = [
    (r"project.json", "project"), (r"integrity.json", "integrity"), (r"branch.json", "branch"),
]


def schema(name):
    with open(os.path.join(ROOT, "schemas", name + ".schema.json"), encoding="utf-8") as handle:
        return json.load(handle)


def schema_for(entry):
    """The schema of an entry of a valid vector, or None."""
    exact = {
        "project.json": "project", "integrity.json": "integrity", "common/meta/meta.json": "meta",
        "attachments/index.json": "attachment-index", "pcb/board.json": "pcb-board",
        "pcb/outline2d.json": "outline2d", "cad/board/outline2d.json": "outline2d",
        "cad/mounts2d.json": "mounts2d", "3dp/3dp.json": "program-record", "3dp/plate/plate.json": "3dp-plate",
        "manufacturing/manufacturing.json": "program-record", "manufacturing/project.json": "manufacturing-job",
    }
    if entry in exact:
        return exact[entry]
    if entry.endswith("/branch.json"):
        return "branch"
    if entry.startswith("docs/") and entry.endswith("/index.json"):
        return "doc-index"
    if entry.endswith("/origin/report.json"):
        return "conversion-report"
    return None


class Vectors(unittest.TestCase):
    def run_vector(self, vector):
        with open(os.path.join(VECTORS, vector["file"]), "rb") as handle:
            blob = handle.read()
        options = vector.get("options", {})
        keys = {}
        if options.get("pubkey"):
            key_id, key = validate.load_public_key(os.path.join(VECTORS, "test-key.pub"))
            keys[key_id] = key
        try:
            found = validate.open_project(blob, keys, options.get("require_signed", ()),
                                          options.get("require_project", False))
        except validate.Refused as error:
            return error.code, []
        return "ok", sorted(([c, b] for c, b in found), key=str)

    def test_every_vector(self):
        for vector in LIST:
            with self.subTest(vector["file"]):
                opened, found = self.run_vector(vector)
                self.assertEqual(opened, vector["open"])
                self.assertEqual(found, sorted(vector["findings"], key=str))

    def test_vectors_are_reproducible(self):
        built = {"%s/%s.eh3d" % (v[0], v[1]): v[3] for v in make_vectors.vectors()}
        on_disk = {os.path.relpath(p, VECTORS).replace(os.sep, "/") for p in glob.glob(VECTORS + "/*/*.eh3d")}
        self.assertEqual(set(built), on_disk)
        for vector in LIST:
            self.assertEqual(canonical.sha256(built[vector["file"]]), vector["sha256"], vector["file"])

    def test_records_of_valid_vectors_fit_the_schemas(self):
        checked = set()
        for vector in LIST:
            if not vector["file"].startswith("valid/"):
                continue
            with zipfile.ZipFile(os.path.join(VECTORS, vector["file"])) as archive:
                for entry in archive.namelist():
                    name = schema_for(entry)
                    if name:
                        value = json.loads(archive.read(entry))
                        self.assertEqual(schema_check.errors(schema(name), value), [], vector["file"] + " " + entry)
                        checked.add(name)
                    if entry.startswith("audit/"):
                        for line in archive.read(entry).splitlines():
                            self.assertEqual(schema_check.errors(schema("audit-line"), json.loads(line)), [])
                            checked.add("audit-line")
        self.assertGreaterEqual(len(checked), 14)

    def test_every_schema_uses_only_checked_keywords(self):
        for path in glob.glob(os.path.join(ROOT, "schemas", "*.json")):
            with open(path, encoding="utf-8") as handle:
                loaded = json.load(handle)
            schema_check.errors(loaded, {}, loaded)


class Primitives(unittest.TestCase):
    def test_canonical_numbers_and_strings(self):
        cases = {0: "0", -0.0: "0", 1.5: "1.5", 100: "100", 1e21: "1e+21", 1e-7: "1e-7", 0.000001: "0.000001",
                 333333333.33333329: "333333333.3333333"}
        for value, expected in cases.items():
            self.assertEqual(canonical.text(value), expected)
        self.assertEqual(canonical.text({"b": "\x01\n", "a": [True, None]}), '{"a":[true,null],"b":"\\u0001\\n"}')
        with self.assertRaises(ValueError):
            canonical.text(2**53 + 1)

    def test_ed25519_rfc_8032_first_vector(self):
        seed = bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
        public = bytes.fromhex("d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a")
        self.assertEqual(ed25519.public_key(seed), public)
        signature = ed25519.sign(seed, b"")
        self.assertTrue(signature.hex().startswith("e5564300c360ac729086e2cc806e828a"))
        self.assertTrue(ed25519.verify(public, b"", signature))
        self.assertFalse(ed25519.verify(public, b"x", signature))

    def test_archive_is_a_normal_zip(self):
        blob = make_vectors.build(make_vectors.project(make_vectors.two()))
        with zipfile.ZipFile(io.BytesIO(blob)) as archive:
            self.assertIsNone(archive.testzip())


if __name__ == "__main__":
    unittest.main()
