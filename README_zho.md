# EH3D-SPEC

项目文件 `.eh3d` 的规范，版本 1.2：一个文件包含整个项目，每个程序各有一个分支。

具有约束力的正文为英文，位于 [`spec/`](spec/)。本 README 只是首页的译文。

语言：[English](README.md) | [Español](README_spa.md) | [Deutsch](README_deu.md) | [Français](README_fra.md) | [Italiano](README_ita.md) | [日本語](README_jpn.md) | [Português](README_por.md) | **中文**

## 内容

| 路径 | 说明 |
| --- | --- |
| [`spec/`](spec/) | 各章节：容器、记录、安全、限制与代码、版本、登记表、未定事项和各规则的测试向量 |
| [`spec/10-factory-package.md`](spec/10-factory-package.md) | 面向制造的包及其回传 |
| [`spec/11-conformance.md`](spec/11-conformance.md) | 一致性：如何检验读取程序和写入程序 |
| [`spec/branches/`](spec/branches/) | 每种分支格式一章 |
| [`spec/formats/`](spec/formats/) | 分支中每个文本文件的键 |
| [`schemas/`](schemas/) | JSON Schema |
| [`registry/`](registry/) | 供程序使用的名称和代码 (`registry.json`) |
| [`vectors/`](vectors/) | 有效和无效的文件及预期结果（`vectors.json`）；写入用例 (`writing.json`) |
| [`tools/`](tools/) | 向量生成器和校验器（Python 3，仅用标准库） |

## 用法

```
py -3 tools/validate.py project.eh3d
py -3 tools/make_vectors.py
py -3 tests/test_validate.py
```

校验器以 `VERIFY=PASS`（退出码 0）或 `VERIFY=FAIL`（退出码 2）结束。它不解密分支，也不评判各程序文件的内容。

`vectors/encryption.json` 包含分支加密的已知答案（第 4.2 章）。

## 项目状态

| 方面 | 状态 |
| --- | --- |
| 规范 1.2 | 🟡 |
| Schema | 🟡 |
| 一致性测试向量 | 🟢 |
| 校验器 | 🟢 |
| 加密向量 | 🟢 |

## 许可

规范文本（`spec/`、各 README 和 `schemas/`）采用 [CC BY 4.0](LICENSE-DOCS)。`tools/` 和 `tests/` 中的脚本采用 [GPL-3.0-or-later](LICENSE)。`vectors/` 中的测试向量以 [CC0-1.0](vectors/LICENSE) 贡献到公有领域：任何程序，无论采用何种许可证，都可以使用它们。

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
