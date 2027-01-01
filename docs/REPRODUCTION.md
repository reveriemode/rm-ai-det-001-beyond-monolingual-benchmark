# Verification and Evidence Limits

`RM-AI-DET-001` is a descriptive black-box audit. This guide distinguishes offline checks of the released aggregate artifacts from reproduction of the raw experiment. Passing local tests does not validate the empirical truth, commercial classifier internals, causal explanations, or performance on natural multilingual writing.

## 1. Offline checks

From this repository's root, with the existing pinned `uv` environment:

```bash
uv run --offline pytest -q
uv run --offline ruff check src scripts tests
uv run --offline python scripts/00_sanity.py
uv run --offline python scripts/03_verify_paper_tables.py
```

These commands spend no money and make no commercial detector calls. If this environment is absent, `uv sync --extra dev` installs the dependencies first; installation may require public package downloads. No detector credentials are needed.

- Unit tests check mathematical helpers, punctuation patterns, artifact hygiene, and stored statistical results.
- `00_sanity.py` checks the supplied hygiene, CMI, TOST/Holm, fixed-effects, and locked-result calculations.
- `03_verify_paper_tables.py` checks 305 manuscript-number and sanitization assertions against supplied aggregates. Hash-locked and checked does not mean raw-score reproduction.

## 2. Evidence inventory

| Artifact | Retained in this checkout | What it supports |
|---|---|---|
| `results/main_analysis_results.json` | Aggregate main-study statistics | Headline counts, intervals, and table checks |
| `results/qwen3_word_initial_control.jsonl` | 520 aggregate NLL control rows, not raw text or response/token observations | Descriptive switch-start comparisons |
| `results/main_tables_summary.md` | Derived reporting summary | Human-readable audit |
| `results/kill_test/report.{json,md}` | Aggregate feasibility-study results | Feasibility-study checking |
| `configs/` and result hashes | Frozen protocol descriptions and internal hashes | Linking released results to their manifests |

The release does not contain the raw human passages and generated passages containing text, the full splice-construction records, the generation runner, per-document/token commercial responses, or each local model's response/token logprobs. Earlier internal experiment records and raw commercial response logs are outside this public package and are not reproduced from this release alone.

Consequently, frozen raw observations cannot support the following additional analyses: document-paired switch-boundary resampling; leave-one-generator-out or generator-balanced checks; matched native-script/Romanized/English comparisons; randomized punctuation interventions; tokenizer variants; per-window language and probability mass measurements; and token-level human/AI spike diagnostics. No values for these pending analyses are inferred from current aggregates. A local raw archive may be restored outside the release only if its provenance and redistribution terms permit it, and the exporter is then rerun; hashes alone cannot recreate missing observations.

The 80 AI documents behind the switch-start counts, reused host parents, and aggregate window counts are not interchangeable independent units. Reported bootstrap or token-level intervals must not be read as document-level inferential intervals unless such an analysis is supplied separately. Similarly, the two-sided Wilson upper bound of about 0.17% for 0/2,220 archival-human observations is not a one-sided upper-risk guarantee. Pre-2022 provenance lowers contamination concern but does not establish contamination-free or domain-matched text.

## 3. Corpus provenance and licenses

All `2,220` unedited archival human passages (`50` pre-study + `2,170` main, zero overlap, plus `15` offline pre-2021 Spanish sanity controls) were drawn from six public pre-ChatGPT corpora without machine translation:

| Source Corpus | License | Temporal Cutoff | Role in Study |
| :--- | :--- | :--- | :--- |
| `FineWeb2` | `ODC-By 1.0` | `CC-MAIN-2021-49` | 50% of non-English RQ1/RQ3/M3 humans, 100% Romanized M2 `hi-en`/`ur-en` |
| `FineWeb` | `ODC-By 1.0` | Pre-2022 | 20 English RQ1 human passages |
| `XL-Sum` | `CC BY-NC-SA 4.0` | Pre-2021 | 490 BBC passages across 10 languages plus digraphic Serbian |
| `Google Dakshina` | `CC BY-SA 4.0` | Pre-2020 | 150 main + 25 pre-study human-attested Romanized Wikipedia passages |
| `Wiki-40B` | `CC BY-SA 4.0` | Pre-2020 | 70 encyclopedia excerpts (20 English, 25 Greek, 25 Filipino) |
| `mC4` | `ODC-By 1.0` | Pre-2022 | 440 main + 25 pre-study bilingual M1 STEM and M2 `es-en`/`ar-en` hosts |

Pre-scoring SHA-256 manifests in `configs/kill_test.json` and `configs/main_study.json` are internal integrity locks, not public preregistration or proof of a source's training-data absence. Legal collection permissions do not imply that the whole corpus can be redistributed. Upstream terms govern reuse.

## 4. Assets and PDF

```bash
uv run --offline python scripts/02_make_assets.py
tectonic --keep-logs --keep-intermediates main.tex
pdftotext -layout main.pdf main.txt
```

Run Tectonic from `paper/`; if its dependency cache is empty, it may fetch public font packages. `pdftotext` comes from Poppler. Any regenerated figure should preserve the returned-label definitions and construct-specific limits in the manuscript. No existing arXiv archive should be described as updated unless it is rebuilt and checked separately.
