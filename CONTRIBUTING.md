# Contributing

A change of the specification follows `spec/06-versioning.md`, section 6.4: the problem, the text, the class of change, what a current implementation does with a new file, and a test vector.

Before sending a change:

1. `py -3 tools/make_vectors.py` if vectors changed.
2. `py -3 tests/test_validate.py` must pass.
3. Add an entry to `CHANGELOG.md`.
4. Keep the eight README files in step. The normative text is the English one in `spec/`.
5. The workflow compares the vectors with the reader of EH3D-COMMON at the commit in `tools/reader_ref.txt`. Move it in the same change that needs a newer reader.

Vectors are synthetic. Never add a file of a real project, a key or a password.
