# Security policy

A `.eh3d` file may come from anybody. Chapters 1, 4 and 5 of the specification say what a reader must refuse. The validator of this repository is a test tool, not a hardened reader: do not use it to protect a system. Its Ed25519 code is slow, not constant time and only for test vectors. The key in `tools/make_vectors.py` is public on purpose.

## Reporting a problem

Please report a weakness of the specification or of an implementation privately to **electrohobby3d@gmail.com**, with the file or the steps that show it. Do not open a public issue for it. You will get an answer as soon as possible; this is a one-person project.
