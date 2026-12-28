# EH3D-SPEC

La specifica del file di progetto `.eh3d`, versione 1.2: un solo file con l'intero progetto e un ramo per ogni programma.

Il testo normativo è in inglese, in [`spec/`](spec/). Questo README è solo una traduzione della pagina iniziale.

Lingue: [English](README.md) | [Español](README_spa.md) | [Deutsch](README_deu.md) | [Français](README_fra.md) | **Italiano** | [日本語](README_jpn.md) | [Português](README_por.md) | [中文](README_zho.md)

## Contenuto

| Percorso | Che cos'è |
| --- | --- |
| [`spec/`](spec/) | I capitoli: contenitore, record, sicurezza, limiti e codici, versioni, registro, punti aperti e vettori di ogni regola |
| [`spec/10-factory-package.md`](spec/10-factory-package.md) | Pacchetto per la fabbricazione e il suo ritorno |
| [`spec/11-conformance.md`](spec/11-conformance.md) | Conformità: come provare un lettore o uno scrittore |
| [`spec/branches/`](spec/branches/) | Un capitolo per formato di ramo |
| [`spec/formats/`](spec/formats/) | Le chiavi di ogni file di testo dei rami |
| [`schemas/`](schemas/) | Schemi JSON |
| [`registry/`](registry/) | Nomi e codici per i programmi (`registry.json`) |
| [`vectors/`](vectors/) | File validi e non validi con il risultato atteso (`vectors.json`); casi di scrittura (`writing.json`) |
| [`tools/`](tools/) | Generatore dei vettori e validatore (Python 3, solo libreria standard) |

## Uso

```
py -3 tools/validate.py project.eh3d
py -3 tools/make_vectors.py
py -3 tests/test_validate.py
```

Il validatore termina con `VERIFY=PASS` (uscita 0) o `VERIFY=FAIL` (uscita 2). Non decifra i rami e non giudica il contenuto dei file dei programmi.

`vectors/encryption.json` contiene le risposte note della cifratura di un ramo (capitolo 4.2).

## Stato del progetto

| Area | Stato |
| --- | --- |
| Specifica 1.2 | 🟡 |
| Schemi | 🟡 |
| Vettori di conformità | 🟢 |
| Validatore | 🟢 |
| Vettori di cifratura | 🟢 |

## Licenza

Il testo della specifica (`spec/`, i README e `schemas/`) è concesso con licenza [CC BY 4.0](LICENSE-DOCS). Gli script di `tools/` e `tests/` sono concessi con licenza [GPL-3.0-or-later](LICENSE). I vettori di prova di `vectors/` sono di pubblico dominio con [CC0-1.0](vectors/LICENSE): qualsiasi programma, con qualunque licenza, può usarli.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
