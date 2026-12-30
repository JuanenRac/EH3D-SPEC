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
| [`tools/`](tools/) | Generatore dei vettori, validatore e un piccolo scrittore (Python 3, solo libreria standard) |

## Uso

```
py -3 tools/validate.py project.eh3d
py -3 tools/make_vectors.py
py -3 tests/test_validate.py
py -3 tools/make_registry.py
py -3 tools/compare_reader.py path/to/eh3d-project
py -3 tools/compare_writer.py path/to/a-writer
```

Gli ultimi due passano tutti i vettori, o tutti i casi di scrittura, a un programma e mostrano le differenze.

Il validatore termina con `VERIFY=PASS` (uscita 0) o `VERIFY=FAIL` (uscita 2); `--json` dà la risposta a un programma. Non decifra i rami e non giudica il contenuto dei file dei programmi.

`vectors/encryption.json` contiene le risposte note della cifratura di un ramo (capitolo 4.2) e `vectors/signatures.json` le firme che una verifica deve accettare o rifiutare (capitolo 4.1).

## Conformità

Un lettore è conforme quando, per ogni voce di `vectors/vectors.json` di cui supporta le parti (`parts`), rifiuta il file con il codice di `open`, oppure lo apre (`"ok"`) e segnala i rilievi elencati. `options` indica la chiave pubblica e le firme richieste. Quando un file ha un solo difetto il codice è fisso; un lettore può segnalare altri rilievi solo se la specifica li chiede. Uno scrittore è conforme quando dà il progetto atteso, o rifiuta con il codice atteso, in tutti i casi di `vectors/writing.json`. I dettagli sono nel capitolo 11.

## Stato del progetto

| Area | Stato |
| --- | --- |
| Specifica 1.2 | 🟡 |
| Schemi | 🟡 |
| Vettori di conformità | 🟢 |
| Casi di scrittura | 🟢 |
| Validatore | 🟢 |
| Vettori di cifratura | 🟢 |

## Licenza

Il testo della specifica (`spec/`, i README e `schemas/`) è concesso con licenza [CC BY 4.0](LICENSE-DOCS). Gli script di `tools/` e `tests/` sono concessi con licenza [GPL-3.0-or-later](LICENSE). I vettori di prova di `vectors/` sono di pubblico dominio con [CC0-1.0](vectors/LICENSE): qualsiasi programma, con qualunque licenza, può usarli.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
