# EH3D-SPEC - tools/compare_writer.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
"""Runs every case of vectors/writing.json through a writer and prints the differences.

usage: compare_writer.py PROGRAM [ARGUMENT]...

The program is called as `PROGRAM [ARGUMENT]... write-case BEFORE OPERATION.json AFTER` (chapter 11.3).
Exit 0 when everything agrees, 2 when not or on a usage error.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import write

VECTORS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "vectors")


def run(command, case, folder):
    before = os.path.join(VECTORS, case["before"])
    operation, after = os.path.join(folder, "operation.json"), os.path.join(folder, "after.eh3d")
    with open(operation, "w", encoding="utf-8") as handle:
        json.dump(case["operation"], handle)
    if os.path.exists(after):
        os.unlink(after)
    with open(before, "rb") as handle:
        original = handle.read()
    done = subprocess.run(command + ["write-case", before, operation, after], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=120,
                          creationflags=0x08000000 if os.name == "nt" else 0)
    with open(before, "rb") as handle:
        if handle.read() != original:
            return ["the file before was changed"]
    if "refused" in case:
        code = re.search(r"EH3D-PKG-\d{3}", done.stdout + done.stderr)
        if done.returncode == 0 or os.path.exists(after):
            return ["written, and %s was expected" % case["refused"]]
        return [] if code and code[0] == case["refused"] else ["another answer: %s" % (done.stdout + done.stderr).strip()]
    if done.returncode or not os.path.exists(after):
        return ["not written: %s" % (done.stdout + done.stderr).strip()]
    with open(after, "rb") as one, open(os.path.join(VECTORS, case["after"]), "rb") as two:
        return write.differences(one.read(), two.read())


def main(argv):
    if not argv:
        print(__doc__, file=sys.stderr)
        return 2
    with open(os.path.join(VECTORS, "writing.json"), encoding="utf-8") as handle:
        cases = json.load(handle)["cases"]
    different = 0
    with tempfile.TemporaryDirectory() as folder:
        for case in cases:
            found = run(argv, case, folder)
            if found:
                different += 1
                print("DIFFERENT %s: %s" % (case["name"], "; ".join(found)))
    print("%d cases, %d different" % (len(cases), different))
    return 2 if different else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
