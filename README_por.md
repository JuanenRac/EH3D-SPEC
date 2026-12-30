# EH3D-SPEC

A especificação do ficheiro de projeto `.eh3d`, versão 1.2: um único ficheiro com o projeto inteiro e um ramo para cada programa.

O texto normativo está em inglês, em [`spec/`](spec/). Este README é apenas uma tradução da página inicial.

Idiomas: [English](README.md) | [Español](README_spa.md) | [Deutsch](README_deu.md) | [Français](README_fra.md) | [Italiano](README_ita.md) | [日本語](README_jpn.md) | **Português** | [中文](README_zho.md)

## Conteúdo

| Caminho | O que é |
| --- | --- |
| [`spec/`](spec/) | Os capítulos: contentor, registos, segurança, limites e códigos, versões, registo, pontos em aberto e vetores de cada regra |
| [`spec/10-factory-package.md`](spec/10-factory-package.md) | Pacote para fabrico e a sua devolução |
| [`spec/11-conformance.md`](spec/11-conformance.md) | Conformidade: como testar um leitor ou um escritor |
| [`spec/branches/`](spec/branches/) | Um capítulo por formato de ramo |
| [`spec/formats/`](spec/formats/) | As chaves de cada ficheiro de texto dos ramos |
| [`schemas/`](schemas/) | Esquemas JSON |
| [`registry/`](registry/) | Nomes e códigos para programas (`registry.json`) |
| [`vectors/`](vectors/) | Ficheiros válidos e inválidos com o resultado esperado (`vectors.json`); casos de escrita (`writing.json`) |
| [`tools/`](tools/) | Gerador de vetores, validador e um pequeno escritor (Python 3, apenas a biblioteca padrão) |

## Utilização

```
py -3 tools/validate.py project.eh3d
py -3 tools/make_vectors.py
py -3 tests/test_validate.py
py -3 tools/make_registry.py
py -3 tools/compare_reader.py path/to/eh3d-project
py -3 tools/compare_writer.py path/to/a-writer
```

Os dois últimos passam todos os vetores, ou todos os casos de escrita, por um programa e mostram as diferenças.

O validador termina com `VERIFY=PASS` (saída 0) ou `VERIFY=FAIL` (saída 2); `--json` dá a resposta a um programa. Não decifra ramos nem avalia o conteúdo dos ficheiros dos programas.

`vectors/encryption.json` contém as respostas conhecidas da cifragem de um ramo (capítulo 4.2) e `vectors/signatures.json` as assinaturas que um verificador deve aceitar ou recusar (capítulo 4.1).

## Conformidade

Um leitor está conforme quando, para cada entrada de `vectors/vectors.json` cujas partes (`parts`) suporta, recusa o ficheiro com o código de `open`, ou o abre (`"ok"`) e comunica as ocorrências da lista. `options` indica a chave pública e as assinaturas exigidas. Quando um ficheiro tem um único defeito, o código é fixo; um leitor só pode comunicar mais ocorrências se a especificação as pedir. Um escritor está conforme quando dá o projeto esperado, ou recusa com o código esperado, em todos os casos de `vectors/writing.json`. Os pormenores estão no capítulo 11.

## Estado do projeto

| Área | Estado |
| --- | --- |
| Especificação 1.2 | 🟡 |
| Esquemas | 🟡 |
| Vetores de conformidade | 🟢 |
| Casos de escrita | 🟢 |
| Validador | 🟢 |
| Vetores de cifra | 🟢 |

## Licença

O texto da especificação (`spec/`, os README e `schemas/`) tem a licença [CC BY 4.0](LICENSE-DOCS). Os scripts de `tools/` e `tests/` têm a licença [GPL-3.0-or-later](LICENSE). Os vetores de teste de `vectors/` são dedicados ao domínio público com [CC0-1.0](vectors/LICENSE): qualquer programa, seja qual for a sua licença, pode usá-los.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
