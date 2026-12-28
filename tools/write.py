# EH3D-SPEC - tools/write.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
"""A small writer that applies the writing rules of chapter 2.8 (stdlib only).

usage: write.py write-case BEFORE.eh3d OPERATION.json AFTER.eh3d

It exists to try the cases of vectors/writing.json (chapter 11.3). Exit 0 when AFTER was
written; exit 2 with the diagnostic code on the first line when the write is refused.
It does not sign, encrypt or decrypt.
"""
import json
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import canonical
import make_vectors
import validate
from validate import Refused


def major(version):
    return version.split(".")[0]


def writable(project, record, operation):
    """Refuse what chapter 2.8 does not let a program write."""
    if project.get("seal") is not None:
        raise Refused(20, "the project is sealed")
    if record is None:
        return
    if record["app"] != operation["app"]:
        raise Refused(17, "the branch belongs to %s" % record["app"])
    if record.get("schema", 1) > 1 or major(record["format"]) != major(operation["format"]):
        raise Refused(24, "a format this program does not handle")
    if record.get("seal") is not None:
        raise Refused(20, "the branch is sealed")
    if record.get("encryption") is not None:
        raise Refused(23, "a clear branch over an encrypted one")


def newer(one, other):
    return max(one, other, key=lambda version: [int(part) for part in version.split(".")])


def apply(blob, operation):
    """The project after an operation, as bytes; Refused when the rules do not allow it."""
    validate.open_project(blob)
    files = validate.read_zip(blob)
    files.pop("integrity.json")
    project = validate.parse_json(files["project.json"])
    branch, own = operation["branch"], operation["branch"] + "/branch.json"
    if not re.fullmatch("(docs/)?" + validate.SEGMENT, branch) or branch in ("docs", "audit") or branch[:2] == "x-":
        raise Refused(9, "not a branch")
    there = any(validate.classify(name)[0] == branch for name in files)
    record = None
    if there:
        try:
            record = validate.branch_record(files[own])
        except (KeyError, ValueError, TypeError, AttributeError):
            raise Refused(15, "a branch whose record cannot be read is not written")
    writable(project, record, operation)
    remaining = [item for item in project["branches"] if item["id"] != branch]
    if operation["do"] == "remove":
        files = {name: data for name, data in files.items() if validate.classify(name)[0] != branch}
        changed = drop_references(files, branch)
        for item in remaining:
            if item["id"] in changed and item.get("record_hash") is not None:
                item["record_hash"] = canonical.sha256(files[item["id"] + "/branch.json"])
    else:
        for name in operation.get("delete", []):
            files.pop("%s/%s" % (branch, name), None)
        for name, text in operation["files"].items():
            files["%s/%s" % (branch, name)] = bytes.fromhex(text)
        prefix = branch + "/"
        content = {name[len(prefix):]: data for name, data in files.items()
                   if validate.classify(name)[0] == branch and name != own}
        record = dict(record or {"schema": 1, "branch": branch, "app": operation["app"], "format": operation["format"]})
        record.pop("signature", None)
        record.update(app_version=operation["app_version"], format=newer(record["format"], operation["format"]),
                      content_hash=canonical.content_hash(content))
        files[own] = canonical.data(record)
        # what the index held about the branch, unknown members included, stays
        item = next((dict(item) for item in project["branches"] if item["id"] == branch), {"id": branch})
        item.update({key: record[key] for key in ("app", "format", "app_version", "content_hash")})
        if item.get("record_hash") is not None:
            item["record_hash"] = canonical.sha256(files[own])
        remaining.append(item)
    project["branches"] = sorted(remaining, key=lambda item: item["id"].encode("utf-8"))
    project.pop("signature", None)
    if "modified" in operation:
        project["modified"] = operation["modified"]
    files["project.json"] = canonical.data(project)
    for name in files:
        validate.check_name(name)
    if set(validate.awkward_names(files)) - set(validate.awkward_names(validate.read_zip(blob))):
        raise Refused(1, "a name that cannot be taken out on every system")
    result = make_vectors.build(files)
    validate.open_project(result)
    return result


def drop_references(files, gone):
    """Remove the references to a branch that left; return the branches whose record changed."""
    changed = set()
    for name in [name for name in files if name.endswith("/branch.json")]:
        holder = validate.classify(name)[0]
        try:
            record = validate.branch_record(files[name])
        except (ValueError, TypeError, AttributeError):
            continue
        if holder is None or holder.startswith("x-") or name != holder + "/branch.json":
            continue
        kept = [item for item in record.get("depends", []) if item["branch"] != gone]
        if len(kept) == len(record.get("depends", [])):
            continue
        record.pop("signature", None)
        record["depends"] = kept
        if not kept:
            record.pop("depends")
        files[name] = canonical.data(record)
        changed.add(holder)
    return changed


def differences(result, expected):
    """What two projects hold differently, entry by entry; empty when a writer passes the case."""
    try:
        findings = validate.open_project(result)
    except Refused as error:
        return ["the result does not open: %s" % error.code]
    wanted = validate.open_project(expected)
    one, two = validate.read_zip(result), validate.read_zip(expected)
    found = ["%s: %s" % (name, "missing" if name not in one else "not expected") for name in set(one) ^ set(two)]
    found += ["%s: other content" % name for name in set(one) & set(two) - {"integrity.json"} if one[name] != two[name]]
    if findings != wanted:
        found.append("findings %s instead of %s" % (sorted(findings, key=str), sorted(wanted, key=str)))
    return sorted(found)


def main(argv):
    if len(argv) != 4 or argv[0] != "write-case":
        print(__doc__, file=sys.stderr)
        return 2
    try:
        with open(argv[1], "rb") as handle:
            blob = handle.read()
        with open(argv[2], encoding="utf-8") as handle:
            operation = json.load(handle)
        result = apply(blob, operation)
    except Refused as error:
        print("%s %s" % (error.code, error))
        return 2
    except (OSError, ValueError, KeyError) as error:
        print("usage error: %s" % error, file=sys.stderr)
        return 2
    folder = os.path.dirname(os.path.abspath(argv[3]))
    handle, temporary = tempfile.mkstemp(dir=folder)
    try:
        with os.fdopen(handle, "wb") as out:
            out.write(result)
        os.replace(temporary, argv[3])
    except OSError as error:
        os.unlink(temporary)
        print("EH3D-PKG-014 %s" % error)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
