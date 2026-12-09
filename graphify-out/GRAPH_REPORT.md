# Graph Report - MyDeepLearningProject  (2026-12-09)

## Corpus Check
- 62 files · ~162,265 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 64 file(s) not represented in the graph (top: .exe 34, .csv 9, (none) 5)
- WARNING: 64 of 174 files seen (37%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 2260 nodes · 4388 edges · 122 communities (47 shown, 75 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 122 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `90713285`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- _
- t
- vt
- te
- ae
- M
- re
- Z
- B
- G
- train.py
- Ae
- kn
- I
- n
- d
- h
- it
- P
- ee
- k
- me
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
- IntentDataset
- devDependencies
- package.json
- random
- be
- U
- we
- pe
- TfidfIntentClassifier
- R
- rules
- c
- .update
- n
- ri
- ht
- ye
- generate_report.py
- i
- ve
- .get
- Vt
- N
- et
- W
- csv
- rules
- D
- qe
- generateMap
- m
- request_json
- l
- expand_12_intents.py
- csv
- classify_with_arbiter
- zn
- IntentDataset
- Lt
- ne
- gen_intents.py
- wt
- qt
- .touch
- at
- e
- ut
- jupyterlab
- train_all.py
- tt
- V
- ii
- prettier
- H
- Je
- ni
- Ln
- o
- F
- hooks
- f
- npm-run-all
- O
- author
- repository
- u
- Oe
- rimraf
- .touch
- stylelint
- stylelint-prettier
- Dt
- ui.py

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
- `_classify()` --calls--> `classify_with_arbiter()`  [EXTRACTED]
  ui.py → arbiter.py
- `_load_pytorch_intent_model()` --calls--> `PyTorchIntentPredictor`  [EXTRACTED]
  ui.py → pytorch_intent.py
- `_classify()` --calls--> `classify_intent()`  [EXTRACTED]
  ui.py → llm_client.py

## Import Cycles
- None detected.

## Communities (122 total, 75 thin omitted)

### Community 0 - "_"
Cohesion: 0.04
Nodes (48): _, activatePlugin(), activatePlugins(), atrule(), Bt, checkMissedSemicolon(), clearData(), colon() (+40 more)

### Community 1 - "t"
Cohesion: 0.06
Nodes (4): new_comm(), register_comm(), register_target(), t

### Community 2 - "vt"
Cohesion: 0.18
Nodes (4): Ie, Le, oe(), vt()

### Community 4 - "ae"
Cohesion: 0.11
Nodes (32): ae(), An(), At(), Cn(), Ct, displayable(), En(), Gt() (+24 more)

### Community 10 - "train.py"
Cohesion: 0.07
Nodes (16): IntentClassifier, sentence_features(), PyTorchIntentPredictor, build_intent_maps(), set_seed(), build_intent_maps(), build_vocab(), evaluate() (+8 more)

### Community 12 - "kn"
Cohesion: 0.10
Nodes (4): Dn, kn, Pn, Rn

### Community 14 - "n"
Cohesion: 0.14
Nodes (36): K(), ae(), ce(), de(), ee(), F(), G(), ge() (+28 more)

### Community 17 - "it"
Cohesion: 0.08
Nodes (5): dt(), it, It(), nt, St()

### Community 28 - "fn"
Cohesion: 0.11
Nodes (21): bn(), brighter(), clamp(), darker(), fn(), formatHsl(), gn(), Gn (+13 more)

### Community 29 - "expand_intents.py"
Cohesion: 0.17
Nodes (11): clean_legacy_rows(), cli(), distribute(), generate_level(), main(), normalize(), read_csv(), render() (+3 more)

### Community 30 - "train_enhanced.py"
Cohesion: 0.10
Nodes (10): build_intent_maps(), build_vocab(), encode_sentence(), IntentDataset, load_data(), load_reviewed_ollama_rows(), prepare_splits(), set_seed() (+2 more)

### Community 31 - "scripts"
Cohesion: 0.08
Nodes (25): scripts, build, build:css, build:labextension, build:labextension:dev, build:lib, build:prod, clean (+17 more)

### Community 32 - "g"
Cohesion: 0.13
Nodes (4): di, g(), lt(), ot

### Community 34 - "IntentDataset"
Cohesion: 0.12
Nodes (6): encode_sentence(), evaluate(), IntentDataset, load_data(), main(), train_validation_split()

### Community 35 - "devDependencies"
Cohesion: 0.07
Nodes (29): css-loader, eslint, eslint-config-prettier, eslint-plugin-prettier, @jupyterlab/builder, prettier, source-map-loader, style-loader (+21 more)

### Community 36 - "package.json"
Cohesion: 0.07
Nodes (28): @jupyterlab/application, @types/node, typescript, @typescript-eslint/parser, yjs, bugs, url, dependencies (+20 more)

### Community 37 - "random"
Cohesion: 0.16
Nodes (9): generate_book_hotel(), generate_get_directions(), generate_rent_car(), generate_travel_alert(), main(), generate_book_flight(), generate_cancel_order(), generate_check_weather() (+1 more)

### Community 42 - "TfidfIntentClassifier"
Cohesion: 0.15
Nodes (3): main(), TfidfIntentClassifier, main()

### Community 44 - "rules"
Cohesion: 0.10
Nodes (20): eslint:recommended, plugin:prettier/recommended, plugin:@typescript-eslint/recommended, eslintConfig, extends, parser, parserOptions, plugins (+12 more)

### Community 48 - "ri"
Cohesion: 0.11
Nodes (3): li, oi, ri

### Community 49 - "ht"
Cohesion: 0.12
Nodes (8): bt(), ft(), gt, ht, Nt(), Pt(), Re(), xt()

### Community 53 - "generate_report.py"
Cohesion: 0.13
Nodes (4): add_para(), add_table(), set_cell_background(), style_table_header()

### Community 54 - "i"
Cohesion: 0.08
Nodes (18): ce(), de(), E(), Fe(), Ge(), He, i(), ie() (+10 more)

### Community 56 - ".get"
Cohesion: 0.09
Nodes (5): ct(), $e, Ke, Qe, S

### Community 61 - "W"
Cohesion: 0.09
Nodes (3): C, ei, W

### Community 62 - "csv"
Cohesion: 0.23
Nodes (5): augment_dataset(), clean_text(), load_dataset(), merge_datasets(), save_dataset()

### Community 63 - "rules"
Cohesion: 0.14
Nodes (14): stylelint-config-recommended, stylelint-config-standard, stylelint-prettier/recommended, stylelint-config-recommended@^13.0.0, stylelint-config-standard@^34.0.0, csstree/validator, property-no-vendor-prefix, selector-class-pattern (+6 more)

### Community 66 - "generateMap"
Cohesion: 0.19
Nodes (18): addAnnotation(), applyPrevMaps(), clearAnnotation(), generate(), generateMap(), generateString(), isAnnotation(), isInline() (+10 more)

### Community 67 - "m"
Cohesion: 0.14
Nodes (5): a(), b(), s(), m(), z()

### Community 68 - "request_json"
Cohesion: 0.17
Nodes (3): JsonResult, request_json(), OllamaClientTests

### Community 70 - "expand_12_intents.py"
Cohesion: 0.28
Nodes (11): allocate(), create_stage(), generate_additions(), load_rows(), main(), make_sentence(), make_slots(), merge_stage() (+3 more)

### Community 72 - "csv"
Cohesion: 0.27
Nodes (4): main(), read_rows(), classify_intent(), IntentPrediction

### Community 73 - "classify_with_arbiter"
Cohesion: 0.14
Nodes (3): classify_with_arbiter(), ArbiterTests, UiBackendTests

### Community 74 - "zn"
Cohesion: 0.20
Nodes (4): Hn, On, Yn, zn

### Community 79 - "gen_intents.py"
Cohesion: 0.44
Nodes (6): build_templates(), fill(), main(), make_rows(), normalized(), read_existing()

### Community 86 - "e"
Cohesion: 0.83
Nodes (3): e(), i(), t()

### Community 88 - "jupyterlab"
Cohesion: 0.29
Nodes (7): extension, load, style, jupyterlab, _build, extension, outputDir

### Community 93 - "ii"
Cohesion: 0.33
Nodes (3): ai, ii, si

### Community 94 - "prettier"
Cohesion: 0.33
Nodes (6): prettier, arrowParens, endOfLine, overrides, singleQuote, trailingComma

### Community 97 - "Je"
Cohesion: 0.33
Nodes (4): Je, ke(), st, xe()

### Community 99 - "Ln"
Cohesion: 0.33
Nodes (3): Ln, Mn, Nn

### Community 102 - "o"
Cohesion: 0.50
Nodes (3): Et, Kt(), o()

### Community 104 - "hooks"
Cohesion: 0.50
Nodes (4): before-build-npm, before-build-python, jupyter-releaser, hooks

### Community 108 - "author"
Cohesion: 0.67
Nodes (3): author, email, name

### Community 109 - "repository"
Cohesion: 0.67
Nodes (3): repository, type, url

### Community 110 - "u"
Cohesion: 0.15
Nodes (3): r(), L, u()

### Community 124 - "ui.py"
Cohesion: 0.11
Nodes (16): batch_route(), _classify(), classify_route(), clear_history_route(), history_route(), home(), _language(), _load_history() (+8 more)

## Knowledge Gaps
- **4 isolated node(s):** `eslint:recommended`, `plugin:prettier/recommended`, `plugin:@typescript-eslint/recommended`, `stylelint-prettier/recommended`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 839 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **75 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `_` connect `_` to `t`, `vt`, `te`, `ae`, `M`, `re`, `Z`, `B`, `G`, `Ae`, `kn`, `I`, `n`, `d`, `h`, `it`, `P`, `ee`, `k`, `me`, `A`, `ge`, `X`, `pt`, `Y`, `o`, `fn`, `g`, `fe`, `be`, `U`, `we`, `pe`, `R`, `c`, `.update`, `n`, `ri`, `ht`, `ye`, `i`, `ve`, `.get`, `Vt`, `N`, `et`, `W`, `D`, `qe`, `generateMap`, `m`, `l`, `zn`, `Lt`, `ne`, `.addClass`, `wt`, `qt`, `.touch`, `at`, `ut`, `.removeClass`, `tt`, `V`, `ii`, `H`, `Je`, `ni`, `Ln`, `o`, `F`, `f`, `O`, `u`, `Oe`, `.touch`, `Dt`?**
  _High betweenness centrality (0.511) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `_` (e.g. with `ae()` and `An()`) actually correct?**
  _`_` has 10 INFERRED edges - model-reasoned connections that need verification._
- **What connects `eslint:recommended`, `plugin:prettier/recommended`, `plugin:@typescript-eslint/recommended` to the rest of the system?**
  _4 weakly-connected nodes found - possible missing edges._
- **Should `_` be split into smaller, more focused modules?**
  _Cohesion score 0.039272963323596234 - nodes in this community are weakly interconnected._
- **Why does `t` connect `t` to `_`, `te`, `ae`, `re`, `n`, `d`, `h`, `A`, `Y`, `o`, `fn`, `g`, `U`, `c`, `.update`, `n`, `i`, `.get`, `._loadFromKernel`, `m`, `ne`, `qt`, `.touch`, `.loadFile`, `f`, `u`?**
  _High betweenness centrality (0.059) - this node is a cross-community bridge._
- **Should `t` be split into smaller, more focused modules?**
  _Cohesion score 0.05764145954521417 - nodes in this community are weakly interconnected._
- **Why does `re` connect `re` to `_`, `ae`, `M`, `we`, `.addClass`, `.update`, `i`, `.removeClass`?**
  _High betweenness centrality (0.047) - this node is a cross-community bridge._