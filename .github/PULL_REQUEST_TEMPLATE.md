<!--
=============================================================================
EH3D-SPEC - Pull request template
Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
=============================================================================
-->

## Summary

Describe the rule, record, schema or vector that changes.

## Validation

- [ ] Ran `py -3 tests/test_validate.py`.
- [ ] A new or changed rule has its vectors, made with `tools/make_vectors.py`, and its row in `spec/09-traceability.md`.
- [ ] Updated the changelog, and all README translations if `README.md` changed.
- [ ] No public file references non-public documentation.

## Compatibility

- [ ] No existing vector changes. If one does, the reason is written below.
- [ ] The effect on files that exist, and on readers and writers, is described below; `None` is explicit when there is none.

<!-- Compatibility impact and the programs that have to follow: -->
