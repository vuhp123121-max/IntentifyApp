# Graph Report - MyDeepLearningProject  (2026-12-09)

## Corpus Check
- 56 files · ~161,261 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 63 file(s) not represented in the graph (top: .exe 34, .csv 9, (none) 5)
- WARNING: 63 of 167 files seen (38%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 2217 nodes · 4296 edges · 127 communities (44 shown, 83 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 120 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `969dd082`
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
- .get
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
- decl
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
- TfidfIntentClassifier
- R
- rules
- Z
- s
- n
- ri
- ht
- .create_child_view
- ye
- generate_report.py
- i
- ve
- Oe
- Vt
- N
- et
- W
- csv
- rules
- .update_mapped_classes
- qe
- generateMap
- a
- C
- l
- expand_12_intents.py
- ni
- zn
- .touch
- llm_client.py
- Lt
- ne
- gen_intents.py
- wt
- qt
- .touch
- at
- .send
- train_all.py
- li
- jupyterlab
- D
- tt
- V
- Yn
- prettier
- H
- In
- Dt
- Ln
- o
- Ft
- F
- hooks
- p
- too_large
- O
- author
- repository
- u
- prettier
- rimraf
- source-map-loader
- stylelint
- stylelint-prettier
- stylelint-config-prettier
- @types/json-schema
- @types/react
- @typescript-eslint/parser
- ui.py
- yjs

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
- `main()` --calls--> `classify_intent()`  [EXTRACTED]
  label_with_ollama.py → llm_client.py
- `_classify()` --calls--> `classify_intent()`  [EXTRACTED]
  ui.py → llm_client.py
- `train()` --calls--> `IntentClassifier`  [EXTRACTED]
  train_enhanced.py → model.py
- `main()` --calls--> `IntentClassifier`  [EXTRACTED]
  train.py → model.py

## Import Cycles
- None detected.

## Communities (127 total, 83 thin omitted)

### Community 0 - "_"
Cohesion: 0.04
Nodes (31): _, activatePlugin(), activatePlugins(), At(), Bt, checkMissedSemicolon(), clearData(), colon() (+23 more)

### Community 4 - "ae"
Cohesion: 0.13
Nodes (30): ae(), An(), brighter(), Cn(), Ct, En(), fn(), gn() (+22 more)

### Community 7 - ".get"
Cohesion: 0.15
Nodes (4): ct(), $e, Ke, Qe

### Community 9 - "G"
Cohesion: 0.06
Nodes (3): clearAnnotation(), G, generate()

### Community 10 - "train.py"
Cohesion: 0.08
Nodes (13): build_intent_maps(), build_vocab(), encode_sentence(), evaluate(), IntentDataset, load_data(), load_model(), main() (+5 more)

### Community 12 - "kn"
Cohesion: 0.10
Nodes (5): Dn, jn(), kn, Pn, Rn

### Community 14 - "n"
Cohesion: 0.09
Nodes (34): c(), K(), ae(), ce(), de(), ee(), F(), G() (+26 more)

### Community 17 - "it"
Cohesion: 0.08
Nodes (5): dt(), it, It(), nt, St()

### Community 21 - "decl"
Cohesion: 0.12
Nodes (23): atrule(), comment(), decl(), emptyRule(), end(), endFile(), freeSemicolon(), getPosition() (+15 more)

### Community 26 - "Y"
Cohesion: 0.05
Nodes (5): f(), p(), m(), z(), Y

### Community 28 - "fn"
Cohesion: 0.12
Nodes (15): ai, bn(), clamp(), darker(), formatHsl(), Gn, ii, _n() (+7 more)

### Community 29 - "expand_intents.py"
Cohesion: 0.17
Nodes (11): clean_legacy_rows(), cli(), distribute(), generate_level(), main(), normalize(), read_csv(), render() (+3 more)

### Community 30 - "train_enhanced.py"
Cohesion: 0.11
Nodes (10): sentence_features(), build_intent_maps(), build_vocab(), encode_sentence(), IntentDataset, load_data(), prepare_splits(), set_seed() (+2 more)

### Community 31 - "scripts"
Cohesion: 0.08
Nodes (25): scripts, build, build:css, build:labextension, build:labextension:dev, build:lib, build:prod, clean (+17 more)

### Community 32 - "g"
Cohesion: 0.13
Nodes (4): di, g(), lt(), ot

### Community 34 - "test.py"
Cohesion: 0.09
Nodes (9): IntentClassifier, build_intent_maps(), encode_sentence(), evaluate(), IntentDataset, load_data(), main(), set_seed() (+1 more)

### Community 35 - "devDependencies"
Cohesion: 0.09
Nodes (23): css-loader, eslint, eslint-config-prettier, eslint-plugin-prettier, @jupyterlab/builder, npm-run-all, style-loader, stylelint-csstree-validator (+15 more)

### Community 36 - "package.json"
Cohesion: 0.09
Nodes (22): @jupyterlab/application, @types/node, bugs, url, dependencies, @jupyterlab/application@^4.0.8, @types/node@^20.9.0, description (+14 more)

### Community 37 - "random"
Cohesion: 0.16
Nodes (9): generate_book_hotel(), generate_get_directions(), generate_rent_car(), generate_travel_alert(), main(), generate_book_flight(), generate_cancel_order(), generate_check_weather() (+1 more)

### Community 39 - "U"
Cohesion: 0.13
Nodes (7): copy(), Je, ke(), st, U, xe(), z()

### Community 42 - "TfidfIntentClassifier"
Cohesion: 0.14
Nodes (3): main(), TfidfIntentClassifier, main()

### Community 44 - "rules"
Cohesion: 0.10
Nodes (20): eslint:recommended, plugin:prettier/recommended, plugin:@typescript-eslint/recommended, eslintConfig, extends, parser, parserOptions, plugins (+12 more)

### Community 49 - "ht"
Cohesion: 0.12
Nodes (7): bt(), ft(), gt, ht, Pt(), Re(), xt()

### Community 53 - "generate_report.py"
Cohesion: 0.14
Nodes (4): add_para(), add_table(), set_cell_background(), style_table_header()

### Community 54 - "i"
Cohesion: 0.07
Nodes (24): ce(), de(), E(), Fe(), Ge(), He, i(), ie() (+16 more)

### Community 62 - "csv"
Cohesion: 0.23
Nodes (5): augment_dataset(), clean_text(), load_dataset(), merge_datasets(), save_dataset()

### Community 63 - "rules"
Cohesion: 0.14
Nodes (14): stylelint-config-recommended, stylelint-config-standard, stylelint-prettier/recommended, stylelint-config-recommended@^13.0.0, stylelint-config-standard@^34.0.0, csstree/validator, property-no-vendor-prefix, selector-class-pattern (+6 more)

### Community 65 - "qe"
Cohesion: 0.14
Nodes (5): e(), i(), t(), qe(), rt()

### Community 66 - "generateMap"
Cohesion: 0.26
Nodes (16): addAnnotation(), applyPrevMaps(), generateMap(), generateString(), isAnnotation(), isInline(), isMap(), isSourcesContent() (+8 more)

### Community 67 - "a"
Cohesion: 0.25
Nodes (3): a(), b(), s()

### Community 70 - "expand_12_intents.py"
Cohesion: 0.25
Nodes (11): allocate(), create_stage(), generate_additions(), load_rows(), main(), make_sentence(), make_slots(), merge_stage() (+3 more)

### Community 73 - "zn"
Cohesion: 0.22
Nodes (3): Hn, On, zn

### Community 79 - "gen_intents.py"
Cohesion: 0.26
Nodes (8): main(), read_rows(), build_templates(), fill(), main(), make_rows(), normalized(), read_existing()

### Community 84 - ".send"
Cohesion: 0.22
Nodes (3): new_comm(), register_comm(), register_target()

### Community 88 - "jupyterlab"
Cohesion: 0.29
Nodes (7): extension, load, style, jupyterlab, _build, extension, outputDir

### Community 94 - "prettier"
Cohesion: 0.33
Nodes (6): prettier, arrowParens, endOfLine, overrides, singleQuote, trailingComma

### Community 97 - "In"
Cohesion: 0.40
Nodes (3): In, Sn, sn()

### Community 99 - "Ln"
Cohesion: 0.33
Nodes (3): Ln, Mn, Nn

### Community 101 - "o"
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
Cohesion: 0.14
Nodes (14): batch_route(), _classify(), classify_route(), clear_history_route(), history_route(), home(), _language(), _load_history() (+6 more)

## Knowledge Gaps
- **4 isolated node(s):** `eslint:recommended`, `plugin:prettier/recommended`, `plugin:@typescript-eslint/recommended`, `stylelint-prettier/recommended`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 828 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **83 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `_` connect `_` to `t`, `vt`, `te`, `ae`, `M`, `re`, `.get`, `B`, `G`, `Ae`, `kn`, `I`, `n`, `d`, `h`, `it`, `P`, `ee`, `k`, `decl`, `A`, `ge`, `X`, `pt`, `Y`, `o`, `fn`, `g`, `fe`, `be`, `U`, `we`, `pe`, `R`, `Z`, `s`, `n`, `ri`, `ht`, `.create_child_view`, `ye`, `i`, `ve`, `Oe`, `Vt`, `N`, `et`, `W`, `.update_mapped_classes`, `qe`, `generateMap`, `a`, `C`, `l`, `ni`, `zn`, `.touch`, `Lt`, `ne`, `.addClass`, `wt`, `qt`, `.touch`, `at`, `.send`, `li`, `.removeClass`, `D`, `tt`, `V`, `Yn`, `H`, `In`, `Dt`, `Ln`, `o`, `Ft`, `F`, `p`, `O`, `u`?**
  _High betweenness centrality (0.538) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `_` (e.g. with `ae()` and `An()`) actually correct?**
  _`_` has 10 INFERRED edges - model-reasoned connections that need verification._
- **What connects `eslint:recommended`, `plugin:prettier/recommended`, `plugin:@typescript-eslint/recommended` to the rest of the system?**
  _4 weakly-connected nodes found - possible missing edges._
- **Should `_` be split into smaller, more focused modules?**
  _Cohesion score 0.03701923076923077 - nodes in this community are weakly interconnected._
- **Why does `t` connect `t` to `_`, `te`, `ae`, `re`, `G`, `n`, `d`, `h`, `A`, `Y`, `o`, `g`, `s`, `n`, `i`, `._loadFromKernel`, `.update_mapped_classes`, `a`, `.update`, `ne`, `qt`, `.touch`, `.send`, `p`, `u`?**
  _High betweenness centrality (0.053) - this node is a cross-community bridge._
- **Should `t` be split into smaller, more focused modules?**
  _Cohesion score 0.08362369337979095 - nodes in this community are weakly interconnected._
- **Why does `o()` connect `o` to `_`, `fe`, `t`, `a`, `N`, `l`, `G`, `n`, `d`, `h`, `it`, `s`, `u`, `A`, `i`, `Y`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._