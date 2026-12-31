# Reproduction Guide

Verification and reproduction protocol for Reverie Mode Technical Report `RM-AI-DET-001` (*Beyond the Monolingual Benchmark*). Every number in `paper/main.pdf` is programmatically checked against the locked aggregate JSONs in `results/`.

---

## 1. Environment Setup and Fast Verification (`< 5s`, `$0`)

Requires Python 3.10+ and [`uv`](https://docs.astral.sh/uv/).

```bash
# Install pinned environment
uv sync --extra dev

# Run unit tests (hygiene, CMI, TOST/Holm, FE regression, artifact integrity)
uv run pytest -v

# Check code formatting and lint rules
uv run ruff check src scripts tests

# Run end-to-end sanity check and paper-table verification
uv run python scripts/00_sanity.py
uv run python scripts/03_verify_paper_tables.py
```

---

## 2. Corpus Provenance and SHA-256 Locks

All `2,220` unedited archival human passages (`50` pre-study + `2,170` main, zero overlap, plus `15` offline pre-2021 Spanish sanity controls) were drawn from six public pre-ChatGPT corpora with zero machine translation:

| Source Corpus | License | Temporal Cutoff | Role in Study |
| :--- | :--- | :--- | :--- |
| `FineWeb2` | `ODC-By 1.0` | `CC-MAIN-2021-49` | 50% of non-English RQ1/RQ3/M3 humans, 100% Romanized M2 `hi-en`/`ur-en` |
| `FineWeb` | `ODC-By 1.0` | Pre-2022 | 20 English RQ1 human passages |
| `XL-Sum` | `CC BY-NC-SA 4.0` | Pre-2021 | 490 BBC News passages across 10 languages plus digraphic Serbian |
| `Google Dakshina` | `CC BY-SA 4.0` | Pre-2020 | 150 main + 25 pre-study human-attested Romanized Wikipedia passages |
| `Wiki-40B` | `CC BY-SA 4.0` | Pre-2020 | 70 encyclopedia excerpts (20 English, 25 Greek, 25 Filipino) |
| `mC4` | `ODC-By 1.0` | Pre-2022 | 440 main + 25 pre-study bilingual `M1` STEM and `M2` `es-en`/`ar-en` hosts |

Pre-scoring SHA-256 manifests (frozen prior to commercial API execution, not filed in an external registry) are recorded in [`configs/kill_test.json`](../configs/kill_test.json) and [`configs/main_study.json`](../configs/main_study.json):

- `kill_test_240.jsonl`: `da0f301e76240fc80136f162dbeeaa07373bba9d9e6138eae511b141c2b4b9e6`
- `main_corpus_5870.jsonl`: `affd16cc36aadb0327f1112fca5eb4cd1835ed2ef14009001adb913ad4b5301d`
- `main_analysis_results.json`: `d3c147cc1fed7976752abd79a0dfb86b5bf61a2d9ae9aa0635979a5b0cd9f8ca`
- `qwen3_word_initial_control.jsonl`: `59ead409c65fb34a352af35b2d929c4cd60ef239846f17c8987286f95c8ddc3d`

---

## 3. Rebuilding Visual Assets and the LaTeX Manuscript

```bash
# Regenerate headline SVG figure and website interactive JSON from locked results
uv run python scripts/02_make_assets.py

# Compile paper/main.pdf cleanly with tectonic (0 warnings, 0 overfull hbox)
cd paper && tectonic main.tex
```

The standalone arXiv submission archive `paper/arxiv_submission_001.tar.gz` bundles `main.tex`, `main.bbl`, `references.bib`, `neurips_2026.sty`, and `00README.json` and is compiled and verified in an isolated `/tmp` directory.
