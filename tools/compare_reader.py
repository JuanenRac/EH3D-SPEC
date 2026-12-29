# EH3D-SPEC - tools/compare_reader.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
"""Runs every vector through an implementation and prints the differences.

usage: compare_reader.py PATH_TO_eh3d-project [PART[,PART]]

The parts are those of chapter 11.1 (core, shared, manufacture, signatures, encryption). With them only the
vectors that need nothing else are run; without them, all.
The program must take `verify FILE [options]` as the reference command line does.
Exit 0 when everything agrees, 2 when not or on a usage error.
"""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate

VECTORS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "vectors")
FINDING = re.compile(r"^(error|warning) (EH3D-PKG-\d{3}).*?\[([^\]]*)\]")
CODE = re.compile(r"EH3D-PKG-\d{3}")


def run(program, vector):
    options = vector.get("options", {})
    command = [program, "verify", os.path.join(VECTORS, vector["file"])]
    if options.get("require_signed"):
        command += ["--require-signed", ",".join(options["require_signed"])]
    if options.get("require_project"):
        command.append("--require-project-signature")
    if options.get("pubkey"):
        command += ["--pubkey", os.path.join(VECTORS, "test-key.pub")]
    done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace",
                          timeout=120, creationflags=0x08000000 if os.name == "nt" else 0)
    return done.returncode, done.stdout + done.stderr


def main(argv):
    validate.plain_output()
    parts = set(argv[1].split(",")) if len(argv) == 2 else {"core", *validate.PARTS}
    if len(argv) not in (1, 2) or not parts <= {"core", *validate.PARTS}:
        print(__doc__, file=sys.stderr)
        return 2
    with open(os.path.join(VECTORS, "vectors.json"), encoding="utf-8") as handle:
        vectors = [vector for vector in json.load(handle)["vectors"] if set(vector["parts"]) <= parts]
    different = 0
    for vector in vectors:
        try:
            status, output = run(argv[0], vector)
        except (OSError, subprocess.TimeoutExpired) as error:
            print("usage error: %s cannot be run: %s" % (argv[0], error), file=sys.stderr)
            return 2
        lines = output.splitlines()
        opened = any(line.startswith("VERIFY=") for line in lines)
        found = sorted({(m[2], None if m[3] == "project" else m[3])
                        for m in map(FINDING.match, lines) if m}, key=str)
        wanted = sorted((tuple(f) for f in vector["findings"]), key=str)
        if vector["open"] == "ok":
            failing = any(not validate.is_warning(code) for code, _ in wanted)
            good = opened and found == wanted and status == (2 if failing else 0)
        else:
            codes = CODE.findall(output)
            good = status != 0 and codes[:1] == [vector["open"]]
        if not good:
            different += 1
            print("DIFFERENT %s: expected %s %s, exit %d\n%s" % (vector["file"], vector["open"], wanted, status,
                                                                 output.strip()))
    print("%d vectors, %d different" % (len(vectors), different))
    return 2 if different else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
