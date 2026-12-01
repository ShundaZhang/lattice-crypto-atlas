# Lattice Crypto Atlas · 格密码地图

面向软件与安全工程师的中文格密码学习网站。从二维格与基的直觉出发，经过 SVP / CVP / BDD、LLL / BKZ、LWE / SIS、模块格，走到 ML-KEM、ML-DSA 与安全实现。

公开站点：https://shundazhang.github.io/lattice-crypto-atlas/

纯静态 HTML、CSS、JavaScript；没有外部脚本或构建依赖。可在本目录运行 python3 -m http.server 8000，然后访问 http://localhost:8000/ 本地预览。

网站包含：

- index.html：八阶段学习路径与概念地图。
- learn.html：可在站内直接阅读的知识导读。
- lab.html：同格不同基、toy 噪声解码两个交互模型；通往六个纯 Python 示例。
- standards.html：NIST 正式标准、接口、工程审查点和资料库。

内容依据公开的 [lattice-based-cryptography-samples](https://github.com/ShundaZhang/lattice-based-cryptography-samples) 学习材料重新编写，并核对 [NIST PQC 标准化状态](https://csrc.nist.gov/Projects/Post-Quantum-Cryptography/Post_Quantum_Cryptography-Standardization)。示例与站内交互仅用于教学，不是生产密码实现。

内容核对：2026-09-24。标准状态和实现建议会变化，使用前请核对正式原文。

## Visual concept expansion · 1 December 2026

Both `learn.html` and `learn.zh.html` now include:

- `#lll-worked`: same lattice/different bases, Gram–Schmidt decomposition,
  size reduction, the exact `(4,1),(7,2)` trace and Lovász condition.
- `#module-keys`: ring/module objects, public `(A,t)` versus small hidden values,
  the fully computed `Z_17[x]/(x^2+1)` example, and negacyclic coefficient shifts.
- `#ntru`: the scalar `q=17,h=10,(f,g)=(2,3)` geometry, equal-lattice bases,
  polynomial dimension and Falcon-style trapdoor conventions.
- `#encoded-keys`: ML-KEM-768 byte layout and ML-DSA high/low split, including
  the distinction between “stored in SK” and “assumed secret”.

Eleven local vector figures per language include four adapted SVG layouts
recovered from the supplied conceptual discussions and seven newly drawn,
mathematically checked figures. The other cached interactive pictures were not
returned as images, so they are not represented as retrieved originals.
`discussion_figures.json` retains only the four selected SVG layouts, not private
conversation transcripts or identifiers. Captions distinguish adaptations from
computed geometry. The time-sensitive research-news claims in the reference
were not imported, and the NTRU name mnemonic was not used as a formal definition.

Rebuild and check using Python standard library only:

```sh
python3 -B build_concepts.py
python3 -B check_navigation.py
python3 -B check_concepts.py
python3 toy_models.py
```

`build_concepts.py` updates marked extensions idempotently while retaining the
base static pages. `toy_models.py` is a public, exact, tiny teaching computation,
not production cryptography or a general-purpose optimized LLL implementation.
Real standards, sampling, encodings and errata must be read separately.

## Abbreviations and notation (2026-12-01)

`glossary.html` / `glossary.zh.html` provide 43 bilingual abbreviations or names,
9 notation entries, related lesson links, and local keyword search. All terms
remain visible without JavaScript. The glossary is linked from every main
navigation; language switching preserves the corresponding reference page.
Names such as NTRU are not assigned invented expansions, and the reference is
not a standardization-status tracker.

Edit `glossary_data.py` and run `python3 -B build_glossary.py`, or rebuild all
concept additions with `python3 -B build_concepts.py`. Verify with
`python3 -B check_glossary.py` as well as the existing navigation/concept checks.
