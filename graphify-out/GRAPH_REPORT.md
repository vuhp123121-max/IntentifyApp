# Graph Report - MyDeepLearningProject  (2026-12-30)

## Corpus Check
- 86 files · ~225,387 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 68 file(s) not represented in the graph (top: .exe 34, .csv 9, (none) 7)
- WARNING: 68 of 225 files seen (30%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 2512 nodes · 4928 edges · 140 communities (49 shown, 91 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 133 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0fdad903`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- _
- t
- C
- te
- ae
- M
- re
- kaggle_upload/train.py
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
- kaggle_upload/ui.py
- A
- ge
- X
- pt
- Y
- o
- Z
- ni
- train_enhanced.py
- scripts
- kaggle_upload/test.py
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
- Q
- n
- data_generation/expand_intents.py
- ht
- ye
- generate_report.py
- i
- ve
- Z
- Vt
- N
- et
- kaggle_upload/train_enhanced.py
- W
- csv
- rules
- g
- qe
- generateMap
- me
- json
- l
- kaggle_upload/expand_12_intents.py
- request_json
- re
- sentence_features
- a
- data_generation/expand_12_intents.py
- ne
- csv
- wt
- qt
- .touch
- at
- data_generation/generate_dataset.py
- ri
- vt
- jupyterlab
- train_all.py
- tt
- V
- ut
- prettier
- H
- Je
- zn
- Ln
- classify_with_arbiter
- data_generation/generate_augmented_data.py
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
- he
- stylelint
- e
- stylelint-prettier
- Dt
- pn
- Lt
- ui.py
- .update
- D
- li
- IntentClassifier
- ke
- ii
- Yn
- new_comm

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
- `main()` --calls--> `classify_intent()`  [EXTRACTED]
  kaggle_upload/label_with_ollama.py → llm_client.py
- `_classify()` --calls--> `classify_intent()`  [EXTRACTED]
  kaggle_upload/ui.py → llm_client.py
- `main()` --calls--> `classify_intent()`  [EXTRACTED]
  scripts/annotation/label_with_ollama.py → llm_client.py
- `main()` --calls--> `IntentClassifier`  [EXTRACTED]
  kaggle_upload/test.py → model.py
- `train()` --calls--> `IntentClassifier`  [EXTRACTED]
  kaggle_upload/train_enhanced.py → model.py

## Import Cycles
- None detected.

## Communities (140 total, 91 thin omitted)

### Community 0 - "_"
Cohesion: 0.04
Nodes (48): _, activatePlugin(), activatePlugins(), atrule(), Bt, checkMissedSemicolon(), clearData(), colon() (+40 more)

### Community 4 - "ae"
Cohesion: 0.11
Nodes (31): ae(), An(), At(), Cn(), Ct, displayable(), En(), Gt() (+23 more)

### Community 7 - "kaggle_upload/train.py"
Cohesion: 0.08
Nodes (13): build_intent_maps(), build_vocab(), encode_sentence(), evaluate(), IntentDataset, load_data(), load_model(), main() (+5 more)

### Community 10 - "train.py"
Cohesion: 0.08
Nodes (13): build_intent_maps(), build_vocab(), encode_sentence(), evaluate(), IntentDataset, load_data(), load_model(), main() (+5 more)

### Community 12 - "kn"
Cohesion: 0.10
Nodes (5): Dn, jn(), kn, Pn, Rn

### Community 14 - "n"
Cohesion: 0.16
Nodes (32): K(), ae(), ce(), de(), ee(), F(), G(), ge() (+24 more)

### Community 17 - "it"
Cohesion: 0.08
Nodes (5): dt(), it, It(), nt, St()

### Community 21 - "kaggle_upload/ui.py"
Cohesion: 0.09
Nodes (19): batch_preview_route(), batch_route(), classify_one(), _classify(), classify_route(), clear_history_route(), history_route(), home() (+11 more)

### Community 30 - "train_enhanced.py"
Cohesion: 0.10
Nodes (10): build_intent_maps(), build_vocab(), encode_sentence(), IntentDataset, load_data(), load_reviewed_ollama_rows(), prepare_splits(), set_seed() (+2 more)

### Community 31 - "scripts"
Cohesion: 0.08
Nodes (25): scripts, build, build:css, build:labextension, build:labextension:dev, build:lib, build:prod, clean (+17 more)

### Community 32 - "kaggle_upload/test.py"
Cohesion: 0.11
Nodes (8): build_intent_maps(), encode_sentence(), evaluate(), IntentDataset, load_data(), main(), set_seed(), train_validation_split()

### Community 35 - "devDependencies"
Cohesion: 0.07
Nodes (29): css-loader, eslint, eslint-config-prettier, eslint-plugin-prettier, @jupyterlab/builder, prettier, source-map-loader, style-loader (+21 more)

### Community 36 - "package.json"
Cohesion: 0.07
Nodes (28): @jupyterlab/application, @types/node, typescript, @typescript-eslint/parser, yjs, bugs, url, dependencies (+20 more)

### Community 37 - "random"
Cohesion: 0.11
Nodes (14): generate_book_hotel(), generate_get_directions(), generate_rent_car(), generate_travel_alert(), main(), generate_book_flight(), generate_cancel_order(), generate_check_weather() (+6 more)

### Community 42 - "TfidfIntentClassifier"
Cohesion: 0.08
Nodes (7): classify_with_arbiter(), main(), TfidfIntentClassifier, main(), main(), TfidfIntentClassifier, main()

### Community 44 - "rules"
Cohesion: 0.10
Nodes (20): eslint:recommended, plugin:prettier/recommended, plugin:@typescript-eslint/recommended, eslintConfig, extends, parser, parserOptions, plugins (+12 more)

### Community 48 - "data_generation/expand_intents.py"
Cohesion: 0.20
Nodes (11): clean_legacy_rows(), cli(), distribute(), generate_level(), main(), normalize(), read_csv(), render() (+3 more)

### Community 49 - "ht"
Cohesion: 0.12
Nodes (7): bt(), ft(), gt, ht, Pt(), Re(), xt()

### Community 53 - "generate_report.py"
Cohesion: 0.09
Nodes (8): add_para(), add_table(), set_cell_background(), style_table_header(), add_para(), add_table(), set_cell_background(), style_table_header()

### Community 54 - "i"
Cohesion: 0.07
Nodes (26): ce(), r(), de(), E(), Et, Fe(), Ge(), He (+18 more)

### Community 56 - "Z"
Cohesion: 0.08
Nodes (6): ct(), $e, Ke, on(), Qe, S

### Community 60 - "kaggle_upload/train_enhanced.py"
Cohesion: 0.10
Nodes (10): build_intent_maps(), build_vocab(), encode_sentence(), IntentDataset, load_data(), load_reviewed_ollama_rows(), prepare_splits(), set_seed() (+2 more)

### Community 62 - "csv"
Cohesion: 0.23
Nodes (5): augment_dataset(), clean_text(), load_dataset(), merge_datasets(), save_dataset()

### Community 63 - "rules"
Cohesion: 0.14
Nodes (14): stylelint-config-recommended, stylelint-config-standard, stylelint-prettier/recommended, stylelint-config-recommended@^13.0.0, stylelint-config-standard@^34.0.0, csstree/validator, property-no-vendor-prefix, selector-class-pattern (+6 more)

### Community 64 - "g"
Cohesion: 0.13
Nodes (4): di, g(), lt(), ot

### Community 66 - "generateMap"
Cohesion: 0.19
Nodes (18): addAnnotation(), applyPrevMaps(), clearAnnotation(), generate(), generateMap(), generateString(), isAnnotation(), isInline() (+10 more)

### Community 68 - "json"
Cohesion: 0.10
Nodes (12): classify_intent(), IntentPrediction, _translate_reasoning_to_vietnamese(), validate(), JsonResult, request_json(), classify_intent(), IntentPrediction (+4 more)

### Community 70 - "kaggle_upload/expand_12_intents.py"
Cohesion: 0.30
Nodes (11): allocate(), create_stage(), generate_additions(), load_rows(), main(), make_sentence(), make_slots(), merge_stage() (+3 more)

### Community 72 - "re"
Cohesion: 0.17
Nodes (11): clean_legacy_rows(), cli(), distribute(), generate_level(), main(), normalize(), read_csv(), render() (+3 more)

### Community 73 - "sentence_features"
Cohesion: 0.09
Nodes (9): sentence_features(), IntentClassifier, sentence_features(), build_intent_maps(), evaluate(), load_data(), main(), set_seed() (+1 more)

### Community 74 - "a"
Cohesion: 0.22
Nodes (4): a(), b(), s(), v()

### Community 76 - "data_generation/expand_12_intents.py"
Cohesion: 0.30
Nodes (11): allocate(), create_stage(), generate_additions(), load_rows(), main(), make_sentence(), make_slots(), merge_stage() (+3 more)

### Community 79 - "csv"
Cohesion: 0.21
Nodes (10): main(), read_rows(), main(), read_rows(), build_templates(), fill(), main(), make_rows() (+2 more)

### Community 84 - "data_generation/generate_dataset.py"
Cohesion: 0.31
Nodes (4): generate_book_flight(), generate_cancel_order(), generate_check_weather(), main()

### Community 88 - "jupyterlab"
Cohesion: 0.29
Nodes (7): extension, load, style, jupyterlab, _build, extension, outputDir

### Community 90 - "train_all.py"
Cohesion: 0.28
Nodes (4): main(), run_step(), main(), run_step()

### Community 94 - "prettier"
Cohesion: 0.33
Nodes (6): prettier, arrowParens, endOfLine, overrides, singleQuote, trailingComma

### Community 97 - "Je"
Cohesion: 0.40
Nodes (3): Je, st, xe()

### Community 98 - "zn"
Cohesion: 0.22
Nodes (3): Hn, On, zn

### Community 99 - "Ln"
Cohesion: 0.33
Nodes (3): Ln, Mn, Nn

### Community 102 - "data_generation/generate_augmented_data.py"
Cohesion: 0.24
Nodes (5): augment_dataset(), clean_text(), load_dataset(), merge_datasets(), save_dataset()

### Community 104 - "hooks"
Cohesion: 0.50
Nodes (4): before-build-npm, before-build-python, jupyter-releaser, hooks

### Community 108 - "author"
Cohesion: 0.67
Nodes (3): author, email, name

### Community 109 - "repository"
Cohesion: 0.67
Nodes (3): repository, type, url

### Community 116 - "e"
Cohesion: 0.83
Nodes (3): e(), i(), t()

### Community 120 - "pn"
Cohesion: 0.11
Nodes (20): bn(), brighter(), clamp(), darker(), fn(), formatHsl(), gn(), Gn (+12 more)

### Community 124 - "ui.py"
Cohesion: 0.10
Nodes (20): PyTorchIntentPredictor, batch_preview_route(), batch_route(), classify_one(), _classify(), classify_route(), clear_history_route(), history_route() (+12 more)

### Community 135 - "ii"
Cohesion: 0.33
Nodes (3): ai, ii, si

### Community 138 - "new_comm"
Cohesion: 0.40
Nodes (3): new_comm(), register_comm(), register_target()

## Knowledge Gaps
- **4 isolated node(s):** `eslint:recommended`, `plugin:prettier/recommended`, `plugin:@typescript-eslint/recommended`, `stylelint-prettier/recommended`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 934 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **91 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `_` connect `_` to `t`, `C`, `te`, `ae`, `M`, `re`, `B`, `G`, `Ae`, `kn`, `I`, `n`, `d`, `h`, `it`, `P`, `ee`, `k`, `A`, `ge`, `X`, `pt`, `Y`, `o`, `Z`, `ni`, `fe`, `be`, `U`, `we`, `pe`, `R`, `c`, `Q`, `n`, `ht`, `ye`, `i`, `ve`, `Z`, `Vt`, `N`, `et`, `W`, `g`, `qe`, `generateMap`, `me`, `l`, `a`, `ne`, `.addClass`, `wt`, `qt`, `.touch`, `at`, `ri`, `vt`, `tt`, `V`, `ut`, `H`, `Je`, `zn`, `Ln`, `F`, `f`, `O`, `u`, `Oe`, `he`, `Dt`, `pn`, `Lt`, `.update`, `.removeClass`, `D`, `li`, `.touch`, `ke`, `ii`, `.sync`, `Yn`, `new_comm`?**
  _High betweenness centrality (0.406) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `_` (e.g. with `ae()` and `An()`) actually correct?**
  _`_` has 10 INFERRED edges - model-reasoned connections that need verification._
- **What connects `eslint:recommended`, `plugin:prettier/recommended`, `plugin:@typescript-eslint/recommended` to the rest of the system?**
  _4 weakly-connected nodes found - possible missing edges._
- **Should `_` be split into smaller, more focused modules?**
  _Cohesion score 0.03702615339406406 - nodes in this community are weakly interconnected._
- **Why does `t` connect `t` to `_`, `ae`, `ke`, `re`, `G`, `new_comm`, `d`, `h`, `A`, `Y`, `o`, `U`, `c`, `n`, `i`, `Z`, `g`, `a`, `.close`, `ne`, `wt`, `qt`, `.touch`, `.update`, `f`, `u`, `pn`, `.update`?**
  _High betweenness centrality (0.045) - this node is a cross-community bridge._
- **Should `t` be split into smaller, more focused modules?**
  _Cohesion score 0.08658536585365853 - nodes in this community are weakly interconnected._
- **Why does `ge` connect `ge` to `_`, `.handleEvent`, `g`, `me`, `ae`, `M`, `pe`, `n`, `.restoreLayout`, `._evtDrop`, `i`?**
  _High betweenness centrality (0.042) - this node is a cross-community bridge._