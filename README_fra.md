# EH3D-SPEC

La spécification du fichier de projet `.eh3d`, version 1.2 : un seul fichier qui contient tout le projet, avec une branche pour chaque programme.

Le texte normatif est en anglais, dans [`spec/`](spec/). Ce README n'est qu'une traduction de la page d'accueil.

Langues : [English](README.md) | [Español](README_spa.md) | [Deutsch](README_deu.md) | **Français** | [Italiano](README_ita.md) | [日本語](README_jpn.md) | [Português](README_por.md) | [中文](README_zho.md)

## Contenu

| Chemin | Ce que c'est |
| --- | --- |
| [`spec/`](spec/) | Les chapitres : conteneur, enregistrements, sécurité, limites et codes, versions, registre, points ouverts et vecteurs de chaque règle |
| [`spec/10-factory-package.md`](spec/10-factory-package.md) | Paquet pour la fabrication et son retour |
| [`spec/11-conformance.md`](spec/11-conformance.md) | Conformité : comment vérifier un lecteur ou un programme d'écriture |
| [`spec/branches/`](spec/branches/) | Un chapitre par format de branche |
| [`spec/formats/`](spec/formats/) | Les clés de chaque fichier texte des branches |
| [`schemas/`](schemas/) | Schémas JSON |
| [`registry/`](registry/) | Noms et codes pour les programmes (`registry.json`) |
| [`vectors/`](vectors/) | Fichiers valides et non valides avec le résultat attendu (`vectors.json`); cas d'écriture (`writing.json`) |
| [`tools/`](tools/) | Générateur de vecteurs et validateur (Python 3, bibliothèque standard seule) |

## Utilisation

```
py -3 tools/validate.py project.eh3d
py -3 tools/make_vectors.py
py -3 tests/test_validate.py
```

Le validateur se termine par `VERIFY=PASS` (code 0) ou `VERIFY=FAIL` (code 2). Il ne déchiffre pas les branches et ne juge pas le contenu des fichiers des programmes.

`vectors/encryption.json` contient les réponses connues du chiffrement d'une branche (chapitre 4.2).

## État du projet

| Domaine | État |
| --- | --- |
| Spécification 1.2 | 🟡 |
| Schémas | 🟡 |
| Vecteurs de conformité | 🟢 |
| Validateur | 🟢 |
| Vecteurs de chiffrement | 🟢 |

## Licence

Le texte de la spécification (`spec/`, les README et `schemas/`) est sous licence [CC BY 4.0](LICENSE-DOCS). Les scripts de `tools/` et `tests/` sont sous [GPL-3.0-or-later](LICENSE). Les vecteurs de test de `vectors/` sont versés dans le domaine public sous [CC0-1.0](vectors/LICENSE) : tout programme, quelle que soit sa licence, peut les utiliser.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
