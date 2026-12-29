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
| [`tools/`](tools/) | Vektorgenerator, Prüfprogramm und ein kleines Schreibprogramm (Python 3, nur Standardbibliothek) |

## Verwendung

```
py -3 tools/validate.py project.eh3d
py -3 tools/make_vectors.py
py -3 tests/test_validate.py
py -3 tools/make_registry.py
py -3 tools/compare_reader.py path/to/eh3d-project
py -3 tools/compare_writer.py path/to/a-writer
```

Die letzten beiden Befehle lassen alle Vektoren oder alle Schreibfälle durch ein Programm laufen und zeigen die Unterschiede.

Das Prüfprogramm endet mit `VERIFY=PASS` (Rückgabe 0) oder `VERIFY=FAIL` (Rückgabe 2); `--json` gibt die Antwort an ein Programm. Es entschlüsselt keine Zweige und bewertet den Inhalt der Programmdateien nicht.

`vectors/encryption.json` enthält die bekannten Ergebnisse der Verschlüsselung eines Zweigs (Kapitel 4.2) und `vectors/signatures.json` die Signaturen, die eine Prüfung annehmen oder ablehnen muss (Kapitel 4.1).

## Konformität

Ein Leseprogramm ist konform, wenn es für jeden Eintrag von `vectors/vectors.json`, dessen Teile (`parts`) es unterstützt, die Datei mit dem Code in `open` ablehnt oder sie öffnet (`"ok"`) und die aufgeführten Befunde meldet. `options` nennt den öffentlichen Schlüssel und die verlangten Signaturen. Hat eine Datei nur einen Fehler, steht der Code fest; weitere Befunde darf ein Leseprogramm nur melden, wenn die Spezifikation sie verlangt. Ein Schreibprogramm ist konform, wenn es in jedem Fall von `vectors/writing.json` das erwartete Projekt liefert oder mit dem erwarteten Code ablehnt. Einzelheiten stehen in Kapitel 11.

## Projektstand

| Bereich | Stand |
| --- | --- |
| Spezifikation 1.2 | 🟡 |
| Schemas | 🟡 |
| Konformitätsvektoren | 🟢 |
| Schreibfälle | 🟢 |
| Prüfprogramm | 🟢 |
| Vektoren für Verschlüsselung | 🟢 |

## Lizenz

Der Text der Spezifikation (`spec/`, die README-Dateien und `schemas/`) steht unter [CC BY 4.0](LICENSE-DOCS). Die Skripte in `tools/` und `tests/` stehen unter [GPL-3.0-or-later](LICENSE). Die Testvektoren in `vectors/` sind mit [CC0-1.0](vectors/LICENSE) gemeinfrei: Jedes Programm darf sie verwenden, gleich unter welcher Lizenz es steht.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
