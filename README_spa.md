# EH3D-SPEC

La especificación del archivo de proyecto `.eh3d`, versión 1.2: un solo archivo con el proyecto entero y una rama para cada programa.

El texto normativo está en inglés, en [`spec/`](spec/). Este README es solo una traducción de la portada.

Idiomas: [English](README.md) | **Español** | [Deutsch](README_deu.md) | [Français](README_fra.md) | [Italiano](README_ita.md) | [日本語](README_jpn.md) | [Português](README_por.md) | [中文](README_zho.md)

## Contenido

| Ruta | Qué es |
| --- | --- |
| [`spec/`](spec/) | Los capítulos: contenedor, registros, seguridad, límites y códigos, versiones, registro, puntos abiertos y vectores de cada regla |
| [`spec/10-factory-package.md`](spec/10-factory-package.md) | Paquete para fabricación y su devolución |
| [`spec/11-conformance.md`](spec/11-conformance.md) | Conformidad: cómo probar un lector o un escritor |
| [`spec/branches/`](spec/branches/) | Un capítulo por formato de rama |
| [`spec/formats/`](spec/formats/) | Las claves de cada archivo de texto de las ramas |
| [`schemas/`](schemas/) | Esquemas JSON |
| [`registry/`](registry/) | Nombres y códigos para programas (`registry.json`) |
| [`vectors/`](vectors/) | Archivos válidos y no válidos con el resultado esperado (`vectors.json`); casos de escritura (`writing.json`) |
| [`tools/`](tools/) | Generador de vectores, validador y un pequeño escritor (Python 3, solo biblioteca estándar) |

## Uso

```
py -3 tools/validate.py project.eh3d
py -3 tools/make_vectors.py
py -3 tests/test_validate.py
py -3 tools/make_registry.py
py -3 tools/compare_reader.py path/to/eh3d-project
py -3 tools/compare_writer.py path/to/a-writer
```

Las dos últimas pasan todos los vectores, o todos los casos de escritura, por un programa y muestran las diferencias.

El validador termina con `VERIFY=PASS` (salida 0) o `VERIFY=FAIL` (salida 2); `--json` da la respuesta a un programa. No descifra ramas ni juzga el contenido de los archivos de cada programa.

`vectors/encryption.json` contiene las respuestas conocidas del cifrado de una rama (capítulo 4.2) y `vectors/signatures.json`, las firmas que un verificador debe aceptar o rechazar (capítulo 4.1).

## Conformidad

Un lector cumple cuando, para cada entrada de `vectors/vectors.json` cuyas partes (`parts`) admite, rechaza el archivo con el código de `open`, o lo abre (`"ok"`) y comunica los hallazgos de la lista. `options` indica la clave pública y las firmas que se exigen. Cuando un archivo tiene un solo defecto, el código es fijo; un lector solo puede comunicar más hallazgos si la especificación los pide. Un escritor cumple cuando da el proyecto esperado, o lo rechaza con el código esperado, en todos los casos de `vectors/writing.json`. Los detalles están en el capítulo 11.

## Estado del proyecto

| Área | Estado |
| --- | --- |
| Especificación 1.2 | 🟡 |
| Esquemas | 🟡 |
| Vectores de conformidad | 🟢 |
| Casos de escritura | 🟢 |
| Validador | 🟢 |
| Vectores de cifrado | 🟢 |

## Licencia

El texto de la especificación (`spec/`, los README y `schemas/`) tiene licencia [CC BY 4.0](LICENSE-DOCS). Los guiones de `tools/` y `tests/` tienen licencia [GPL-3.0-or-later](LICENSE). Los vectores de prueba de `vectors/` se dedican al dominio público con [CC0-1.0](vectors/LICENSE): cualquier programa, tenga la licencia que tenga, puede usarlos.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
