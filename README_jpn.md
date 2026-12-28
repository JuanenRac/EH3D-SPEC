# EH3D-SPEC

プロジェクトファイル `.eh3d` の仕様、バージョン 1.2 です。1つのファイルにプロジェクト全体を収め、プログラムごとに1つのブランチを持ちます。

規定となる本文は英語で、[`spec/`](spec/) にあります。この README はトップページの翻訳にすぎません。

言語: [English](README.md) | [Español](README_spa.md) | [Deutsch](README_deu.md) | [Français](README_fra.md) | [Italiano](README_ita.md) | **日本語** | [Português](README_por.md) | [中文](README_zho.md)

## 内容

| パス | 説明 |
| --- | --- |
| [`spec/`](spec/) | 各章: コンテナ、レコード、セキュリティ、上限とコード、バージョン、登録簿、未確定事項、各ルールのベクター |
| [`spec/10-factory-package.md`](spec/10-factory-package.md) | 製造向けパッケージとその返却 |
| [`spec/11-conformance.md`](spec/11-conformance.md) | 適合性: 読み込みと書き込みの確認方法 |
| [`spec/branches/`](spec/branches/) | ブランチ形式ごとの章 |
| [`spec/formats/`](spec/formats/) | ブランチ内の各テキストファイルのキー |
| [`schemas/`](schemas/) | JSON スキーマ |
| [`registry/`](registry/) | プログラム向けの名前とコード (`registry.json`) |
| [`vectors/`](vectors/) | 正しいファイルと誤ったファイル、期待される結果 (`vectors.json`)、書き込みのケース (`writing.json`) |
| [`tools/`](tools/) | ベクター生成ツールと検証ツール (Python 3、標準ライブラリのみ) |

## 使い方

```
py -3 tools/validate.py project.eh3d
py -3 tools/make_vectors.py
py -3 tests/test_validate.py
```

検証ツールは `VERIFY=PASS` (終了コード 0) または `VERIFY=FAIL` (終了コード 2) で終わります。ブランチの復号はせず、各プログラムのファイルの中身は判定しません。

`vectors/encryption.json` にはブランチ暗号化の既知の正解 (第 4.2 章) が入っています。

## プロジェクトの状況

| 分野 | 状況 |
| --- | --- |
| 仕様 1.2 | 🟡 |
| スキーマ | 🟡 |
| 適合性テストベクター | 🟢 |
| 検証ツール | 🟢 |
| 暗号化のベクター | 🟢 |

## ライセンス

仕様の文章 (`spec/`、README、`schemas/`) は [CC BY 4.0](LICENSE-DOCS) です。`tools/` と `tests/` のスクリプトは [GPL-3.0-or-later](LICENSE) です。`vectors/` のテストベクターは [CC0-1.0](vectors/LICENSE) でパブリックドメインに提供しています。ライセンスを問わず、どのプログラムでも利用できます。

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
