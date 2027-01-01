# EH3D-SPEC - tests/test_validate.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
import contextlib
import glob
import io
import json
import os
import random
import re
import sys
import tempfile
import unittest
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import branch_crypto  # noqa: E402
import canonical  # noqa: E402
import ed25519  # noqa: E402
import make_registry  # noqa: E402
import make_vectors  # noqa: E402
import schema_check  # noqa: E402
import validate  # noqa: E402
import write  # noqa: E402

VECTORS = os.path.join(ROOT, "vectors")
with open(os.path.join(VECTORS, "vectors.json"), encoding="utf-8") as handle:
    LIST = json.load(handle)["vectors"]

SCHEMA_OF = [
    (r"project.json", "project"), (r"integrity.json", "integrity"), (r"branch.json", "branch"),
]

# Members written by somebody else before they had a meaning: a reader warns, and the schema, which is what a
# writer writes, refuses that member and no other.
OF_SOMEBODY_ELSE = {
    ("valid/preview-not-a-name.eh3d", "common/meta/meta.json"): "$.preview",
    ("valid/extensions-of-somebody-else.eh3d", "project.json"): "$.extensions",
}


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
        "manufacturing/project.json": "manufacturing-job", "common/release.json": "release",
        "code/code.json": "code", "firmware/firmware.json": "firmware", "assembly/assembly.json": "assembly",
        "test/test.json": "test", "product/product.json": "product",
        "code/inventory.cdx.json": "inventory", "firmware/inventory.cdx.json": "inventory",
    }
    if entry in exact:
        return exact[entry]
    if entry.endswith("/branch.json"):
        return "branch"
    if entry.startswith("production/lots/") and entry.endswith("/lot.json"):
        return "production-lot"
    if entry.startswith("docs/") and entry.endswith("/index.json"):
        return "doc-index"
    if entry.endswith("/origin/report.json"):
        return "conversion-report"
    return None


class Vectors(unittest.TestCase):
    def run_vector(self, vector, parts=validate.PARTS):
        with open(os.path.join(VECTORS, vector["file"]), "rb") as handle:
            blob = handle.read()
        options = vector.get("options", {})
        keys = {}
        if options.get("pubkey"):
            key_id, key = validate.load_public_key(os.path.join(VECTORS, "test-key.pub"))
            keys[key_id] = key
        try:
            found = validate.open_project(blob, keys, options.get("require_signed", ()),
                                          options.get("require_project", False), parts)
        except validate.Refused as error:
            return error.code, []
        return "ok", sorted(([c, b] for c, b in found), key=str)

    def test_every_vector(self):
        for vector in LIST:
            with self.subTest(vector["file"]):
                opened, found = self.run_vector(vector)
                self.assertEqual(opened, vector["open"])
                self.assertEqual(found, sorted(vector["findings"], key=str))

    def test_the_parts_named_are_enough(self):
        """A reader that has only the parts a vector names gives the same result (chapter 11.1)."""
        for vector in LIST:
            with self.subTest(vector["file"]):
                self.assertLessEqual(set(vector["parts"]), set(validate.PARTS))
                self.assertEqual(self.run_vector(vector, tuple(vector["parts"])),
                                 (vector["open"], sorted(vector["findings"], key=str)))
        self.assertGreater(sum(not vector["parts"] for vector in LIST), 100)

    def test_vectors_are_reproducible(self):
        built = {"%s/%s.eh3d" % (v[0], v[1]): v[3] for v in make_vectors.vectors()}
        on_disk = {os.path.relpath(p, VECTORS).replace(os.sep, "/") for p in glob.glob(VECTORS + "/*valid/*.eh3d")}
        self.assertEqual(set(built), on_disk)
        for vector in LIST:
            self.assertEqual(canonical.sha256(built[vector["file"]]), vector["sha256"], vector["file"])

    def test_a_minor_later_than_the_published_one_is_read(self):
        with open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8") as handle:
            published = tuple(int(part) for part in re.search(r"^## \[(\d+)\.(\d+)\.\d+\]", handle.read(), re.M).groups())
        later = []
        for vector in LIST:
            if vector["file"].startswith("valid/") and not vector["findings"]:
                with zipfile.ZipFile(os.path.join(VECTORS, vector["file"])) as archive:
                    if "project.json" in archive.namelist():
                        major, minor = json.loads(archive.read("project.json"))["format_version"].split(".")[:2]
                        if int(major) == published[0] and int(minor) > published[1]:
                            later.append(vector["file"])
        self.assertIn("valid/future-minor.eh3d", later)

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
                        wrong = schema_check.errors(schema(name), value)
                        member = OF_SOMEBODY_ELSE.get((vector["file"], entry))
                        if wrong and ["EH3D-PKG-031", "cad"] in vector["findings"] and entry == "cad/branch.json":
                            member = "$.encryption"
                        if member:
                            self.assertEqual([error.split(":")[0] for error in wrong], [member], vector["file"])
                        else:
                            self.assertEqual(wrong, [], vector["file"] + " " + entry)
                        checked.add(name)
                    for stem, shape in (("/units.jsonl", "production-unit"), ("/issues.jsonl", "production-issue")):
                        if entry.startswith("production/lots/") and entry.endswith(stem):
                            for line in archive.read(entry).splitlines():
                                self.assertEqual(schema_check.errors(schema(shape), json.loads(line)), [])
                                checked.add(shape)
                    if entry.startswith("audit/"):
                        for line in archive.read(entry).splitlines():
                            self.assertEqual(schema_check.errors(schema("audit-line"), json.loads(line)), [])
                            checked.add("audit-line")
        self.assertGreaterEqual(len(checked), 24)

    def test_the_end_of_a_pattern_is_the_end_of_the_text(self):
        shape = {"type": "string", "pattern": "^[a-z]+$"}
        self.assertEqual(schema_check.errors(shape, "abc"), [])
        self.assertEqual(schema_check.errors(shape, "abc\n"), ["$: pattern"])

    def test_every_schema_uses_only_checked_keywords(self):
        for path in glob.glob(os.path.join(ROOT, "schemas", "*.json")):
            with open(path, encoding="utf-8") as handle:
                loaded = json.load(handle)
            schema_check.errors(loaded, {}, loaded)


class Writing(unittest.TestCase):
    """The writing rules, with the cases of vectors/writing.json."""

    def setUp(self):
        with open(os.path.join(VECTORS, "writing.json"), encoding="utf-8") as handle:
            self.cases = json.load(handle)["cases"]

    def blob(self, name):
        with open(os.path.join(VECTORS, name), "rb") as handle:
            return handle.read()

    def test_the_small_writer_passes_every_case(self):
        for case in self.cases:
            with self.subTest(case["name"]):
                if "refused" in case:
                    with self.assertRaises(validate.Refused) as raised:
                        write.apply(self.blob(case["before"]), case["operation"])
                    self.assertEqual(raised.exception.code, case["refused"])
                else:
                    result = write.apply(self.blob(case["before"]), case["operation"])
                    self.assertEqual(write.differences(result, self.blob(case["after"])), [])

    def test_a_writer_that_breaks_a_rule_is_noticed(self):
        """The file before, given back as it is, is never the right answer."""
        for case in self.cases:
            if "after" in case:
                with self.subTest(case["name"]):
                    self.assertNotEqual(write.differences(self.blob(case["before"]), self.blob(case["after"])), [])

    def test_cases_are_reproducible_and_listed_in_chapter_9(self):
        files, cases = make_vectors.writing_files()
        self.assertEqual(cases, self.cases)
        on_disk = {os.path.relpath(p, VECTORS).replace(os.sep, "/") for p in glob.glob(VECTORS + "/writing/*")}
        self.assertEqual(set(files), on_disk)
        for name, blob in files.items():
            self.assertEqual(blob, self.blob(name), name)
        with open(os.path.join(ROOT, "spec", "09-traceability.md"), encoding="utf-8") as handle:
            table = handle.read().split("## 2.8 Writing", 1)[1].split("\n## ", 1)[0]
        named = set(re.findall("`((?:write|refuse|remove)(?:-[a-z]+)*)`", table))
        self.assertEqual(named, {case["name"] for case in cases})


class Registry(unittest.TestCase):
    def test_the_file_is_that_of_the_chapters(self):
        with open(make_registry.PATH, encoding="utf-8") as handle:
            text = handle.read()
        self.assertEqual(text, make_registry.text())
        codes = json.loads(text)["codes"]
        self.assertEqual([item["code"] for item in codes], ["EH3D-PKG-%03d" % n for n in range(1, len(codes) + 1)])
        self.assertEqual({int(item["code"][-3:]) for item in codes if item["level"] == "warning"}, validate.WARNINGS)


class Output(unittest.TestCase):
    def answer(self, name):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            status = validate.main([os.path.join(VECTORS, name + ".eh3d"), "--json"])
        return status, json.loads(out.getvalue())

    def test_json_of_the_three_kinds_of_answer(self):
        status, answer = self.answer("valid/name-for-windows")
        self.assertEqual((status, answer["open"], answer["pass"]), (0, "ok", True))
        self.assertEqual(answer["findings"], [{"code": "EH3D-PKG-027", "level": "warning", "branch": "x-a"}])
        status, answer = self.answer("invalid/branch-hash")
        self.assertEqual((status, answer["open"], answer["pass"]), (2, "ok", False))
        status, answer = self.answer("invalid/truncated")
        self.assertEqual((status, answer["open"], answer["pass"]), (2, "EH3D-PKG-007", False))


class SafeNames(unittest.TestCase):
    def test_the_name_a_writer_gives_to_an_attachment(self):
        for name in ("note.txt", "R\u00e9sum\u00e9 v2 (final).pdf", "\u90e8\u54c1.pdf", "archive.tar.gz", "console.txt"):
            self.assertTrue(validate.safe_file_name(name), name)
        for name in ("CON", "con.txt", "COM0", "a:b.txt", "a, b.txt", "a;b", "what?.txt", "line\nfeed", "dot.", " a", "a ",
                     "-rf", ".hidden", "photo\u202egnp.exe", "a\u3164", "a\u200d"):
            self.assertFalse(validate.safe_file_name(name), name)

    def test_a_name_the_console_cannot_print_is_no_failure(self):
        blob = make_vectors.build(make_vectors.project({"x-a": {"files": {"\u90e8\u54c1/CON": b"x"}}}))
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "a.eh3d")
            with open(path, "wb") as handle:
                handle.write(blob)
            raw = io.BytesIO()
            out = io.TextIOWrapper(raw, encoding="cp1252")
            with contextlib.redirect_stdout(out):
                self.assertEqual(validate.main([path]), 2)
            out.flush()
            self.assertIn(b"EH3D-PKG-001", raw.getvalue())


class Traceability(unittest.TestCase):
    def test_the_table_names_every_vector_and_no_other(self):
        with open(os.path.join(ROOT, "spec", "09-traceability.md"), encoding="utf-8") as handle:
            rows = [line.split("|")[3] for line in handle if line.startswith("| ") and line.count("|") == 4]
        named = {name for cell in rows for name in re.findall("`([a-z0-9-]+)`", cell)}
        self.assertEqual(named, {v["file"].split("/")[1][:-len(".eh3d")] for v in LIST})


class Encryption(unittest.TestCase):
    def test_argon2id_of_rfc_9106(self):
        tag = branch_crypto.argon2id(b"\x01" * 32, b"\x02" * 16, 32, 3, 4, 32, b"\x03" * 8, b"\x04" * 12)
        self.assertEqual(tag.hex(), "0d640df58d78766c08c037a34a8b53c9d01ef0452d75b65eb52520e96b01e659")

    def test_xchacha20_poly1305_of_the_irtf_draft(self):
        plain = (b"Ladies and Gentlemen of the class of '99: If I could offer you only one tip for the future, "
                 b"sunscreen would be it.")
        out = branch_crypto.xchacha20_poly1305(bytes(range(0x80, 0xa0)), bytes(range(0x40, 0x58)), plain,
                                               bytes.fromhex("50515253c0c1c2c3c4c5c6c7"))
        self.assertEqual(out[:16].hex(), "bd6d179d3e83d43b9576579493c0e939")
        self.assertEqual(out[-16:].hex(), "c0875924c1c7987947deafd8780acf49")

    def test_known_answers_are_those_of_the_file(self):
        with open(os.path.join(VECTORS, "encryption.json"), encoding="utf-8") as handle:
            cases = json.load(handle)["cases"]
        self.assertEqual(cases, make_vectors.encryption_cases())
        with zipfile.ZipFile(os.path.join(VECTORS, "valid", "encrypted-known-password.eh3d")) as archive:
            for case in cases:
                stored = archive.read(case["branch"] + "/" + case["name"])
                self.assertEqual(stored.hex(), case["stored"])
                self.assertEqual(len(stored), len(bytes.fromhex(case["plain"])) + 41)

    def test_passwords_open_as_the_file_says(self):
        with open(os.path.join(VECTORS, "encryption.json"), encoding="utf-8") as handle:
            cases = json.load(handle)["password_cases"]
        self.assertEqual(cases, make_vectors.password_cases())
        for case in cases:
            with self.subTest(case["name"]):
                plain = branch_crypto.open_with_password(
                    case["typed"], bytes.fromhex(case["salt"]), case["m"], case["t"], case["p"], case["branch"],
                    case["file"], bytes.fromhex(case["stored"]))
                self.assertEqual(plain, bytes.fromhex(case["plain"]) if case["opens"] else None)


    def test_records_are_accepted_or_refused_as_the_file_says(self):
        with open(os.path.join(VECTORS, "encryption.json"), encoding="utf-8") as handle:
            cases = json.load(handle)["record_cases"]
        self.assertEqual(cases, make_vectors.record_cases())
        shape = schema("branch")
        beyond = set()
        for case in cases:
            with self.subTest(case["name"]):
                fits = not schema_check.errors(shape["$defs"]["encryption"], case["encryption"], shape)
                if case["accepted"]:
                    branch_crypto.parameters(case["encryption"])
                    self.assertTrue(fits)
                else:
                    self.assertEqual(case["code"], "EH3D-PKG-015")
                    self.assertRaises(ValueError, branch_crypto.parameters, case["encryption"])
                    if fits:
                        beyond.add(case["name"])
        # two numbers that are right apart and not together are more than a schema can say
        self.assertEqual(beyond, {"encryption-memory-too-small", "encryption-work-too-large"})


class Signatures(unittest.TestCase):
    def test_every_case_has_the_answer_of_the_file(self):
        with open(os.path.join(VECTORS, "signatures.json"), encoding="utf-8") as handle:
            cases = json.load(handle)["cases"]
        self.assertEqual(cases, make_vectors.signature_cases())
        for case in cases:
            with self.subTest(case["name"]):
                public, message, signature = (bytes.fromhex(case[key]) for key in ("public_key", "message", "signature"))
                self.assertEqual(ed25519.verify(public, message, signature), case["valid"])

    def test_a_point_of_order_8(self):
        point = ed25519.point_of_order_8()
        for wrong in (point, make_vectors.NEUTRAL):
            self.assertTrue(ed25519._small_order(ed25519._decompress(wrong)))
        self.assertFalse(ed25519._small_order(ed25519._decompress(make_vectors.PUBLIC)))


class Texts(unittest.TestCase):
    """What the texts say twice, or in eight languages, agrees."""

    def read(self, *parts):
        with open(os.path.join(ROOT, *parts), encoding="utf-8") as handle:
            return handle.read()

    def test_the_readme_files_have_the_same_parts(self):
        def shape(text):
            sections = re.split("^## ", text, flags=re.M)[1:]
            commands = re.search("```\n(.*?)```", text, re.S)[1]
            status = next(part for part in sections if "\U0001f7e2" in part)
            named = [set(re.findall("`(vectors/[a-z]+\\.json|--json|parts|options)`", part)) for part in sections]
            return len(sections), commands, re.findall("[\U0001f7e1\U0001f7e2]", status), named

        english = shape(self.read("README.md"))
        for path in glob.glob(os.path.join(ROOT, "README_*.md")):
            with self.subTest(os.path.basename(path)):
                self.assertEqual(shape(self.read(path)), english)

    def test_the_repository_has_dependabot_and_the_templates(self):
        self.assertIn("package-ecosystem: github-actions", self.read(".github", "dependabot.yml"))
        shown = [(".github", "PULL_REQUEST_TEMPLATE.md")] + [
            (".github", "ISSUE_TEMPLATE", name + ".yml")
            for name in ("bug-report", "config", "documentation", "improvement")]
        for parts in shown:
            with self.subTest(parts[-1]):
                # the licence file of this repository has no extension
                self.assertNotIn("LICENSE.md", self.read(*parts))

    def test_the_reference_reader_is_a_fixed_commit(self):
        self.assertRegex(self.read("tools", "reader_ref.txt"), "\\A[0-9a-f]{40}\n\\Z")
        workflow = self.read(".github", "workflows", "ci.yml")
        self.assertIn("${READER_REF:-$(cat tools/reader_ref.txt)}", workflow)
        self.assertNotIn("default: main", workflow)

    def test_the_waiting_times_of_cnc_are_compared_in_one_unit(self):
        rows = re.findall(r"^\| (\d+) \| (\d+) \| (taken|reported) \|$", self.read("spec", "formats", "cnc.md"), re.M)
        self.assertGreaterEqual(len(rows), 4)
        for wait, busy, result in rows:
            self.assertEqual(result == "taken", int(wait) >= 1000 * int(busy), (wait, busy))


class Hostile(unittest.TestCase):
    """Damage from a fixed rule: the validator answers, and never with another exception."""

    def answer(self, blob):
        try:
            validate.open_project(blob, {make_vectors.KEY_ID: make_vectors.PUBLIC})
        except validate.Refused:
            pass

    def test_changed_and_cut_archives(self):
        source = random.Random(20260001)
        seeds = []
        for vector in LIST:
            with open(os.path.join(VECTORS, vector["file"]), "rb") as handle:
                seeds.append(handle.read())
        for round_ in range(3000):
            blob = bytearray(source.choice(seeds))
            for _ in range(source.randint(1, 4)):
                blob[source.randrange(len(blob))] ^= 1 << source.randrange(8)
            if round_ % 5 == 0:
                blob = blob[:source.randrange(len(blob))]
            with self.subTest(round=round_):
                self.answer(bytes(blob))

    def test_records_of_any_shape_under_a_sound_archive(self):
        source = random.Random(20260002)
        values = [None, True, -1, 0, 1, 2 ** 64, 1.5, "", "x", "1.0", "\ud800", [], [1], {}, {"a": 1}]
        base = make_vectors.project(dict(make_vectors.two(), **make_vectors.docs_branches(),
                                         **make_vectors.attachment_branch(), **{"cnc": {"files": {"a.txt": b"a"}}},
                                         firmware=make_vectors.firmware_branch(), test=make_vectors.test_branch(),
                                         production=make_vectors.production_branch(sign=False),
                                         product=make_vectors.product_branch()),
                                    # an algorithm nobody has: the list is judged and nothing is computed
                                    record={"extensions": [{"id": "x-a", "content_hash": "0" * 64}],
                                            "signature": {"algorithm": "later", "key_id": "x", "value": "x"}})
        records = [name for name in base if name.endswith(".json")]

        def places(value):
            if isinstance(value, dict):
                for key, item in value.items():
                    yield value, key
                    yield from places(item)
            elif isinstance(value, list):
                for number, item in enumerate(value):
                    yield value, number
                    yield from places(item)

        for round_ in range(1500):
            files = dict(base)
            name = source.choice(records)
            record = json.loads(files[name])
            found = list(places(record))
            if not found:
                continue
            holder, key = source.choice(found)
            holder[key] = source.choice(values)
            files[name] = json.dumps(record).encode("ascii")
            if name != "project.json":
                # the hashes follow, so that the records of the branches are read and compared
                branch = validate.classify(name)[0]
                content = {n[len(branch) + 1:]: d for n, d in files.items() if n.startswith(branch + "/")}
                content.pop("branch.json", None)
                head = json.loads(files["project.json"])
                for item in head["branches"]:
                    if item["id"] == branch:
                        item["content_hash"] = canonical.content_hash(content)
                files["project.json"] = canonical.data(head)
            with self.subTest(round=round_, record=name, member=key, value=holder[key]):
                self.answer(make_vectors.build(files))

    def test_a_record_nested_very_deeply(self):
        for depth in (900, 100000):
            files = make_vectors.project({"cnc": {"files": {"a.txt": b"a"}}}, sign=("cnc",))
            for name in ("project.json", "cnc/branch.json"):
                files[name] = files[name].replace(b'{', b'{"deep":' + b"[" * depth + b"]" * depth + b",", 1)
                with self.subTest(depth=depth, record=name):
                    self.answer(make_vectors.build(files))

    def test_a_changed_field_of_a_local_header_is_refused(self):
        source = random.Random(20260003)
        blob = make_vectors.build(make_vectors.project(make_vectors.two()))
        headers = [at for at in range(len(blob) - 4) if blob[at:at + 4] == b"PK\x03\x04"]
        for round_ in range(600):
            # flags, method, CRC and the two sizes: offsets 6 to 9 and 14 to 25 of a local header
            at = source.choice(headers) + source.choice(list(range(6, 10)) + list(range(14, 26)))
            changed = bytearray(blob)
            changed[at] ^= source.randint(1, 255)
            with self.subTest(round=round_, at=at):
                with self.assertRaises(validate.Refused) as raised:
                    validate.open_project(bytes(changed))
                self.assertEqual(raised.exception.code, "EH3D-PKG-007")

    def test_random_json_text_in_the_records(self):
        source = random.Random(20260004)
        pieces = [b"{", b"}", b"[", b"]", b",", b":", b'"a"', b'"\\ud800"', b"1e999", b"9" * 500, b"null",
                  b"[" * 200, b"]" * 200, b" ", b"\xff"]
        base = make_vectors.project({"cnc": {"files": {"a.txt": b"a"}}}, sign=("cnc",))
        for round_ in range(1500):
            files = dict(base)
            name = source.choice(["project.json", "cnc/branch.json"])
            text = bytearray(files[name])
            for _ in range(source.randint(1, 3)):
                at = source.randrange(len(text))
                text[at:at + source.randrange(3)] = source.choice(pieces)
            files[name] = bytes(text)
            with self.subTest(round=round_, record=name):
                self.answer(make_vectors.build(files))

    def test_damaged_elf_images(self):
        source = random.Random(20260005)
        for bits in (1, 2):
            seed = bytearray(make_vectors.elf((".text", 1), (".symtab", 2)))
            seed[4] = bits
            for round_ in range(1000):
                data = bytearray(seed)
                for _ in range(source.randint(1, 4)):
                    data[source.randrange(len(data))] = source.randrange(256)
                if round_ % 4 == 0:
                    data = data[:source.randrange(len(data))]
                with self.subTest(bits=bits, round=round_):
                    try:
                        validate.elf_is_clean(bytes(data))
                    except ValueError:
                        pass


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
