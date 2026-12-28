# EH3D-SPEC

Die Spezifikation der Projektdatei `.eh3d`, Version 1.2: eine einzige Datei mit dem ganzen Projekt und einem Zweig für jedes Programm.

Der normative Text ist englisch und liegt in [`spec/`](spec/). Dieses README ist nur eine Übersetzung der Startseite.

Sprachen: [English](README.md) | [Español](README_spa.md) | **Deutsch** | [Français](README_fra.md) | [Italiano](README_ita.md) | [日本語](README_jpn.md) | [Português](README_por.md) | [中文](README_zho.md)

## Inhalt

| Pfad | Inhalt |
| --- | --- |
| [`spec/`](spec/) | Die Kapitel: Container, Datensätze, Sicherheit, Grenzen und Codes, Versionen, Register, offene Punkte und die Vektoren je Regel |
| [`spec/10-factory-package.md`](spec/10-factory-package.md) | Paket für die Fertigung und seine Rückgabe |
| [`spec/11-conformance.md`](spec/11-conformance.md) | Konformität: wie man ein Lese- oder Schreibprogramm prüft |
| [`spec/branches/`](spec/branches/) | Ein Kapitel je Zweigformat |
| [`spec/formats/`](spec/formats/) | Die Schlüssel jeder Textdatei in den Zweigen |
| [`schemas/`](schemas/) | JSON-Schemas |
| [`registry/`](registry/) | Namen und Codes für Programme (`registry.json`) |
| [`vectors/`](vectors/) | Gültige und ungültige Dateien mit erwartetem Ergebnis (`vectors.json`); Schreibfälle (`writing.json`) |
| [`tools/`](tools/) | Vektorgenerator und Prüfprogramm (Python 3, nur Standardbibliothek) |

## Verwendung

```
py -3 tools/validate.py project.eh3d
py -3 tools/make_vectors.py
py -3 tests/test_validate.py
```

Das Prüfprogramm endet mit `VERIFY=PASS` (Rückgabe 0) oder `VERIFY=FAIL` (Rückgabe 2). Es entschlüsselt keine Zweige und bewertet den Inhalt der Programmdateien nicht.

`vectors/encryption.json` enthält die bekannten Ergebnisse der Verschlüsselung eines Zweigs (Kapitel 4.2).

## Projektstand

| Bereich | Stand |
| --- | --- |
| Spezifikation 1.2 | 🟡 |
| Schemas | 🟡 |
| Konformitätsvektoren | 🟢 |
| Prüfprogramm | 🟢 |
| Vektoren für Verschlüsselung | 🟢 |

## Lizenz

Der Text der Spezifikation (`spec/`, die README-Dateien und `schemas/`) steht unter [CC BY 4.0](LICENSE-DOCS). Die Skripte in `tools/` und `tests/` stehen unter [GPL-3.0-or-later](LICENSE). Die Testvektoren in `vectors/` sind mit [CC0-1.0](vectors/LICENSE) gemeinfrei: Jedes Programm darf sie verwenden, gleich unter welcher Lizenz es steht.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
