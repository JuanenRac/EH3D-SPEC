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
| [`tools/`](tools/) | Gerador de vetores e validador (Python 3, apenas a biblioteca padrão) |

## Utilização

```
py -3 tools/validate.py project.eh3d
py -3 tools/make_vectors.py
py -3 tests/test_validate.py
```

O validador termina com `VERIFY=PASS` (saída 0) ou `VERIFY=FAIL` (saída 2). Não decifra ramos nem avalia o conteúdo dos ficheiros dos programas.

`vectors/encryption.json` contém as respostas conhecidas da cifragem de um ramo (capítulo 4.2).

## Estado do projeto

| Área | Estado |
| --- | --- |
| Especificação 1.2 | 🟡 |
| Esquemas | 🟡 |
| Vetores de conformidade | 🟢 |
| Validador | 🟢 |
| Vetores de cifra | 🟢 |

## Licença

O texto da especificação (`spec/`, os README e `schemas/`) tem a licença [CC BY 4.0](LICENSE-DOCS). Os scripts de `tools/` e `tests/` têm a licença [GPL-3.0-or-later](LICENSE). Os vetores de teste de `vectors/` são dedicados ao domínio público com [CC0-1.0](vectors/LICENSE): qualquer programa, seja qual for a sua licença, pode usá-los.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
