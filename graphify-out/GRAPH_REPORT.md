# Graph Report - MyDeepLearningProject  (2026-12-08)

## Corpus Check
- 51 files · ~160,185 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 62 file(s) not represented in the graph (top: .exe 34, .csv 9, (none) 5)
- WARNING: 62 of 161 files seen (39%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 2191 nodes · 4239 edges · 138 communities (46 shown, 92 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 119 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `68128b8c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- _
- t
- i
- te
- ae
- M
- re
- .get
- B
- G
- train.py
- Ae
- kn
- I
- K
- d
- h
- it
- P
- ee
- k
- Q
- A
- ge
- X
- pt
- Y
- o
- fn
- expand_intents.py
- train_enhanced.py
- scripts
- g
- fe
- test.py
- devDependencies
- package.json
- random
- be
- U
- we
- pe
- c
- R
- rules
- n
- generate_report.py
- decl
- ri
- ht
- ye
- generateMap
- m
- Oe
- Vt
- N
- et
- IntentDataset
- W
- csv
- rules
- .update
- qe
- me
- a
- C
- l
- expand_12_intents.py
- f
- ni
- Pn
- .touch
- zn
- Lt
- ne
- gen_intents.py
- wt
- qt
- .touch
- at
- ii
- IntentDataset
- .update
- jupyterlab
- ut
- tt
- V
- vt
- prettier
- H
- IntentDataset
- Dt
- Ln
- zn
- F
- hooks
- e
- .handleKeyEvent
- O
- author
- repository
- llm_client.py
- rimraf
- stylelint
- stylelint-prettier
- train_all.py
- sentence_features
- Je
- o
- ui.py
- Ft
- Tt
- prettier
- source-map-loader
- stylelint-config-prettier
- @types/json-schema
- @types/react
- @typescript-eslint/parser
- yjs
- jt
- Ue
- Xn

## God Nodes (most connected - your core abstractions)
1. `_` - 313 edges
2. `t` - 104 edges
3. `d()` - 68 edges
4. `G` - 61 edges
5. `k` - 59 edges
6. `M` - 58 edges
7. `ge` - 57 edges
8. `n()` - 57 edges
9. `o()` - 56 edges
10. `te` - 56 edges

## Surprising Connections (you probably didn't know these)
- `Q` --indirect_call--> `e()`  [INFERRED]
  .venv-1/share/jupyter/nbextensions/jupyter-js-widgets/extension.js → .venv-1/share/jupyter/labextensions/jupyterlab_pygments/static/747.67662283a5707eeb4d4c.js
- `qe()` --indirect_call--> `e()`  [INFERRED]
  .venv-1/share/jupyter/nbextensions/jupyter-js-widgets/extension.js → .venv-1/share/jupyter/labextensions/jupyterlab_pygments/static/747.67662283a5707eeb4d4c.js
- `_classify()` --calls--> `classify_intent()`  [EXTRACTED]
  ui.py → llm_client.py
- `main()` --calls--> `IntentClassifier`  [EXTRACTED]
  test.py → model.py
- `train()` --calls--> `IntentClassifier`  [EXTRACTED]
  train_enhanced.py → model.py

## Import Cycles
- None detected.

## Communities (138 total, 92 thin omitted)

### Community 0 - "_"
Cohesion: 0.04
Nodes (23): _, activatePlugin(), activatePlugins(), Bt, checkMissedSemicolon(), clearData(), colon(), constructor() (+15 more)

### Community 1 - "t"
Cohesion: 0.08
Nodes (4): new_comm(), register_comm(), register_target(), t

### Community 2 - "i"
Cohesion: 0.14
Nodes (15): ce(), de(), E(), Fe(), Ge(), He, i(), Ie (+7 more)

### Community 4 - "ae"
Cohesion: 0.17
Nodes (24): ae(), An(), Cn(), Ct, En(), gn(), Gt(), Ht() (+16 more)

### Community 7 - ".get"
Cohesion: 0.05
Nodes (7): ct(), $e, Ke, on(), Qe, S, Z

### Community 10 - "train.py"
Cohesion: 0.12
Nodes (9): IntentClassifier, build_intent_maps(), evaluate(), load_data(), load_model(), main(), save_model(), set_seed() (+1 more)

### Community 14 - "K"
Cohesion: 0.13
Nodes (37): K(), ae(), ce(), de(), ee(), F(), G(), ge() (+29 more)

### Community 17 - "it"
Cohesion: 0.08
Nodes (5): dt(), it, It(), nt, St()

### Community 21 - "Q"
Cohesion: 0.13
Nodes (4): J, le(), Le, Q

### Community 25 - "pt"
Cohesion: 0.08
Nodes (3): mt, Mt(), pt

### Community 28 - "fn"
Cohesion: 0.14
Nodes (16): bn(), brighter(), clamp(), darker(), fn(), formatHsl(), Gn, mn() (+8 more)

### Community 29 - "expand_intents.py"
Cohesion: 0.17
Nodes (11): clean_legacy_rows(), cli(), distribute(), generate_level(), main(), normalize(), read_csv(), render() (+3 more)

### Community 30 - "train_enhanced.py"
Cohesion: 0.16
Nodes (7): build_intent_maps(), build_vocab(), load_data(), prepare_splits(), set_seed(), split_data(), train()

### Community 31 - "scripts"
Cohesion: 0.08
Nodes (25): scripts, build, build:css, build:labextension, build:labextension:dev, build:lib, build:prod, clean (+17 more)

### Community 32 - "g"
Cohesion: 0.14
Nodes (4): di, g(), lt(), ot

### Community 34 - "test.py"
Cohesion: 0.15
Nodes (6): build_intent_maps(), evaluate(), load_data(), main(), set_seed(), train_validation_split()

### Community 35 - "devDependencies"
Cohesion: 0.09
Nodes (23): css-loader, eslint, eslint-config-prettier, eslint-plugin-prettier, @jupyterlab/builder, npm-run-all, style-loader, stylelint-csstree-validator (+15 more)

### Community 36 - "package.json"
Cohesion: 0.09
Nodes (22): @jupyterlab/application, @types/node, bugs, url, dependencies, @jupyterlab/application@^4.0.8, @types/node@^20.9.0, description (+14 more)

### Community 37 - "random"
Cohesion: 0.29
Nodes (5): generate_book_hotel(), generate_get_directions(), generate_rent_car(), generate_travel_alert(), main()

### Community 44 - "rules"
Cohesion: 0.10
Nodes (20): eslint:recommended, plugin:prettier/recommended, plugin:@typescript-eslint/recommended, eslintConfig, extends, parser, parserOptions, plugins (+12 more)

### Community 46 - "generate_report.py"
Cohesion: 0.14
Nodes (4): add_para(), add_table(), set_cell_background(), style_table_header()

### Community 47 - "decl"
Cohesion: 0.12
Nodes (23): atrule(), comment(), decl(), emptyRule(), end(), endFile(), freeSemicolon(), getPosition() (+15 more)

### Community 48 - "ri"
Cohesion: 0.09
Nodes (4): D, li, oi, ri

### Community 49 - "ht"
Cohesion: 0.12
Nodes (7): bt(), ft(), gt, ht, Pt(), Re(), xt()

### Community 53 - "generateMap"
Cohesion: 0.18
Nodes (18): addAnnotation(), applyPrevMaps(), clearAnnotation(), generate(), generateMap(), generateString(), isAnnotation(), isInline() (+10 more)

### Community 54 - "m"
Cohesion: 0.07
Nodes (9): r(), j(), L, m(), z(), p(), q(), s() (+1 more)

### Community 60 - "IntentDataset"
Cohesion: 0.17
Nodes (4): encode_sentence(), IntentDataset, make_loaders(), train_validation_split()

### Community 62 - "csv"
Cohesion: 0.13
Nodes (9): augment_dataset(), clean_text(), load_dataset(), merge_datasets(), save_dataset(), generate_book_flight(), generate_cancel_order(), generate_check_weather() (+1 more)

### Community 63 - "rules"
Cohesion: 0.14
Nodes (14): stylelint-config-recommended, stylelint-config-standard, stylelint-prettier/recommended, stylelint-config-recommended@^13.0.0, stylelint-config-standard@^34.0.0, csstree/validator, property-no-vendor-prefix, selector-class-pattern (+6 more)

### Community 67 - "a"
Cohesion: 0.18
Nodes (3): a(), b(), s()

### Community 70 - "expand_12_intents.py"
Cohesion: 0.25
Nodes (11): allocate(), create_stage(), generate_additions(), load_rows(), main(), make_sentence(), make_slots(), merge_stage() (+3 more)

### Community 75 - "zn"
Cohesion: 0.25
Nodes (5): displayable(), hn(), Hn, On, rgb()

### Community 79 - "gen_intents.py"
Cohesion: 0.35
Nodes (6): build_templates(), fill(), main(), make_rows(), normalized(), read_existing()

### Community 84 - "ii"
Cohesion: 0.33
Nodes (3): ai, ii, si

### Community 88 - "jupyterlab"
Cohesion: 0.29
Nodes (7): extension, load, style, jupyterlab, _build, extension, outputDir

### Community 94 - "prettier"
Cohesion: 0.33
Nodes (6): prettier, arrowParens, endOfLine, overrides, singleQuote, trailingComma

### Community 99 - "Ln"
Cohesion: 0.33
Nodes (3): Ln, Mn, Nn

### Community 102 - "zn"
Cohesion: 0.24
Nodes (3): ei, Yn, zn

### Community 104 - "hooks"
Cohesion: 0.50
Nodes (4): before-build-npm, before-build-python, jupyter-releaser, hooks

### Community 105 - "e"
Cohesion: 0.83
Nodes (3): e(), i(), t()

### Community 108 - "author"
Cohesion: 0.67
Nodes (3): author, email, name

### Community 109 - "repository"
Cohesion: 0.67
Nodes (3): repository, type, url

### Community 120 - "Je"
Cohesion: 0.40
Nodes (3): Je, st, xe()

### Community 121 - "o"
Cohesion: 0.50
Nodes (3): Et, Kt(), o()

### Community 124 - "ui.py"
Cohesion: 0.14
Nodes (14): batch_route(), _classify(), classify_route(), clear_history_route(), history_route(), home(), _language(), _load_history() (+6 more)

### Community 127 - "Tt"
Cohesion: 0.67
Nodes (3): At(), Ne(), Tt()

## Knowledge Gaps
- **4 isolated node(s):** `eslint:recommended`, `plugin:prettier/recommended`, `plugin:@typescript-eslint/recommended`, `stylelint-prettier/recommended`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 817 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **92 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `_` connect `_` to `t`, `i`, `te`, `ae`, `M`, `re`, `.get`, `B`, `G`, `Ae`, `kn`, `I`, `K`, `d`, `h`, `it`, `P`, `ee`, `k`, `Q`, `A`, `ge`, `X`, `pt`, `Y`, `o`, `fn`, `g`, `fe`, `be`, `U`, `we`, `pe`, `c`, `R`, `n`, `decl`, `ri`, `ht`, `ye`, `generateMap`, `m`, `Oe`, `Vt`, `N`, `et`, `W`, `.update`, `qe`, `me`, `a`, `C`, `l`, `f`, `ni`, `Pn`, `.touch`, `zn`, `Lt`, `ne`, `.addClass`, `wt`, `qt`, `.touch`, `at`, `ii`, `.update`, `.removeClass`, `ut`, `tt`, `V`, `vt`, `H`, `Dt`, `Ln`, `zn`, `F`, `.handleKeyEvent`, `O`, `Je`, `o`, `Ft`, `Tt`, `jt`, `Ue`, `Xn`?**
  _High betweenness centrality (0.573) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `_` (e.g. with `ae()` and `An()`) actually correct?**
  _`_` has 10 INFERRED edges - model-reasoned connections that need verification._
- **What connects `eslint:recommended`, `plugin:prettier/recommended`, `plugin:@typescript-eslint/recommended` to the rest of the system?**
  _4 weakly-connected nodes found - possible missing edges._
- **Should `_` be split into smaller, more focused modules?**
  _Cohesion score 0.04472396925227114 - nodes in this community are weakly interconnected._
- **Why does `k` connect `k` to `_`, `a`, `ae`, `l`, `.get`, `c`, `.addClass`, `Q`, `m`, `._loadFromKernel`, `X`?**
  _High betweenness centrality (0.068) - this node is a cross-community bridge._
- **Should `t` be split into smaller, more focused modules?**
  _Cohesion score 0.07536231884057971 - nodes in this community are weakly interconnected._
- **Why does `te` connect `te` to `_`, `t`, `i`, `me`, `ae`, `M`, `be`, `c`, `Ae`, `.touch`, `ne`, `.addClass`?**
  _High betweenness centrality (0.065) - this node is a cross-community bridge._