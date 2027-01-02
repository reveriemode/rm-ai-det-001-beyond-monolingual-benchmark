<p align="center">
  <img src="assets/poster-1600x900.png" alt="Reverie Mode RM-AI-DET-001: Beyond the Monolingual Benchmark" width="100%" />
</p>

<p align="center">
  <strong>Reverie Mode &middot; Tier 1: Lab Note &middot; <code>RM-AI-DET-001</code></strong><br />
  <a href="https://reveriemode.org/research/ai-detection/001-beyond-monolingual-benchmark"><strong>Research Page</strong></a> &middot;
  <a href="https://reveriemode.org/research/ai-detection/001-beyond-monolingual-benchmark/course"><strong>Interactive Course</strong></a> &middot;
  <a href="paper/main.pdf"><strong>Paper (PDF)</strong></a> &middot;
  <a href="docs/ARCHITECTURE.md"><strong>Code Docs</strong></a> &middot;
  <a href="docs/REPRODUCTION.md"><strong>Reproduction</strong></a> &middot;
  <a href="#citation"><strong>BibTeX</strong></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Release%20Tier-Tier%201%3A%20Lab%20Note-6E1423.svg" alt="Tier 1: Lab Note" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-1C1113.svg" alt="License: MIT" /></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/Python-3.10%2B-1C1113.svg" alt="Python 3.10+" /></a>
  <a href="https://reveriemode.org"><img src="https://img.shields.io/badge/Reverie%20Mode-reveriemode.org-100306.svg" alt="Reverie Mode" /></a>
</p>

---

## Overview

> **Verification & Scope (`Tier 1: Lab Note`)**
> - **Verified in this repository:** Aggregate cell tables (`2,480 + 2,100 + 1,290 = 5,870` main passages plus `240` pre-study passages), `2,170` distinct main archival human source hashes, `520`-row `Qwen3-4B` switch-point NLL control (`+2.822` nats), unit tests, and automated table assertions (`uv run pytest -q && uv run python scripts/03_verify_paper_tables.py`).
> - **Not peer-reviewed or raw-response reconstructible:** Released as a Reverie Mode Tier 1 descriptive Lab Note; commercial API terms and corpus licenses preclude shipping raw passages or row-level vendor JSON responses (`docs/REPRODUCTION.md`), so commercial AUROCs and span counts verify at aggregate level.
> - **Where this stops holding:** Limited to spaced scripts on late-December 2026 API versions (`3` generator strata per Dravidian slice, `400` parent hosts across `1,290` partial-edit passages); `Mixed` labels are partial-AI verdicts rather than complete misses; and punctuation and omitted-field patterns are observational associations rather than proved internal splitter or router mechanisms.

Single-language web false-positive tables leave multilingual, mixed-language, Romanized, and partially edited prose largely untested. This descriptive black-box audit measures returned scores, labels, and metadata across `6,110` pre-2022 archival human and constructed 2026 machine passages under frozen late-2026 detector versions.

**Short answer: not reliably outside clean single-language prose.** Across `6,110` passages, `Pangram 4.2` recorded zero false alarms on `2,220` pre-2022 human texts (`2,170` main + `50` pre-study), yet labeled every tested Bengali (`80/80`) and Urdu (`80/80`) human article containing one pasted AI paragraph (`30%` AI) as `Human` (`80/110` in Hindi), and on `120` pure AI Telugu essays labeled `16` `Human` and `40` `Mixed` (only `64/120` labeled purely `AI`). Auto-routed `Sapling` omitted its language-support fields on `70.50%` to `100.00%` of mixed and Latin-typed slices (returning version `1.3.11`) and on `300` Latin-typed Hindi, Urdu, and Bengali AI texts returned `203` `Human` and `89` `Mixed` verdicts, scoring `292/300` (`97.33%`) below its `0.5` cutoff despite `0.9645` continuous ranking accuracy (`AUROC`). A `Mixed` verdict still flags partial AI, and punctuation or missing-field patterns are observed associations rather than proved internal mechanisms.

> **New to multilingual detection?** Read the plain-English overview and interactive course on [reveriemode.org/research/ai-detection/001-beyond-monolingual-benchmark](https://reveriemode.org/research/ai-detection/001-beyond-monolingual-benchmark).

---

## Key Findings

1. **Cross-lingual transfer vs. generator-modulated Dravidian label shifts (`RQ1`, `2,480` docs).** `Pangram 4.2` records `0/2,220` (`0.00%`) non-Human labels on unedited archival human prose (an illustrative `0.135%` one-sided 95% document-level upper bound under independence, holding at `0.00%` on our zero-digit human subset) and achieves `0.00%` strict-AI FNR (`+/- 5 pp` TOST `p < 0.0001`) on unsupported Latin (`id`, `sw`, `fil`), supported omitted-FNR Greek, digraphic Serbian (`srp_Cyrl` vs. `srp_Latn`), and unsupported Bengali. In unsupported Dravidian scripts (`120` generated essays across `3` generator strata each), Tamil yields `96` `AI`, `21` `Mixed`, and `3` `Human` (`20.00%` non-strict-AI, `2.50%` `Human`), while Telugu yields `64` `AI`, `40` `Mixed`, and `16` `Human` (`46.67%` non-strict-AI, `13.33%` `Human`). Within Tamil (`p = 0.99`) and Telugu (`p = 0.48`), token fertility does not predict non-strict labels; generator model modulates them (`claude-sonnet-5-5` `35.71%` / `64.29%` vs. `gpt-6-luna` `4.76%` / `35.71%`, Fisher `p = 0.0007` and `0.016`).
2. **Omitted support fields, version `1.3.11` responses, and Romanized cutoffs (`RQ2`, `2,100` new docs).** Auto-routed `Sapling` achieves `0.00%` AI FNR when `ml20261222` appears, yet omits both `language` and `language_supported` from its JSON response (returning version `1.3.11` with `low_confidence: false`) on `70.50%` (`282/400`) of supported-script code-switching (`es-en`, `ar-en`), `99.50%` (`398/400`) of Romanized code-switching (`hi-en`, `ur-en`), and `100.00%` (`660/660`) of pure Romanized text. On primary South Asian Romanization (`hin_Latn`, `urd_Latn`, `ben_Latn`), `Sapling` returns `8` `AI`, `89` `Mixed`, and `203` `Human` verdicts (`67.67%` `Human`), scoring `292/300` (`97.33%`) below `0.5` despite `0.9645` continuous AUROC (`0.9454` to `0.9810`, vs. a `0.9455` punctuation-and-layout surface baseline on `RQ1`).
3. **Punctuation-associated miss patterns on paired 30%-AI splices (`RQ3`, `1,290` passages across `400` parent hosts: `400` unedited, `490` splices, `400` polishes).** On identical pre-2022 non-English parent hosts, `Pangram 4.2` recovers `28.91%` mean AI share in Spanish (`3.42 pp` error) and `28.99%` in Arabic (`2.03 pp` error), yet labels `72.73%` (`80/110`) of Hindi, `100.00%` (`80/80`) of Bengali, and `100.00%` (`80/80`) of Urdu tested 30%-AI splices `Human`. Within `FineWeb2` Hindi alone, multi-period hosts detect `7/11` splices (`7/8` unique hosts) vs. `0/44` splices (`0/32` unique hosts, per-host Fisher `p = 4.3e-7`). Across all `5,870` main-study documents (`415` multi-segment documents), `100.00%` (`1,451/1,451`) of returned output-span boundaries fall on ASCII `.`, `?`, or `!` and `0` fall on `U+0964` or `U+06D4`. Returned spans do not observe the internal splitter or prove that punctuation alone caused the misses.
4. **Fixed-effects fertility null, 128-token headroom, and controlled switch spikes (`RQ4`).** Adding language fixed effects drops the `RQ3` fertility-vs-error correlation from `r = 0.5187` to `r = 0.0593` (`p = 0.19`). Expanding `DetectRL-X` from `128` to `512` tokens adds `+0.1148` to `+0.1822` AUROC on the nine slices starting below `0.88`, unflipped `Fast-DetectGPT` climbs from `0.6875` to `0.8825` at `S = 1024` in Telugu (`n = 20+20`), and code-switch word starts inject `+2.822` nats of excess `Qwen3-4B` NLL above within-document non-switch word starts (`p = 4.5e-33`).

---

## Results at a Glance

<p align="center">
  <img src="assets/fig_multilingual_gaps.svg" alt="Paired 30% AI splice recovery and binary strict-AI miss rates across scripts and mixing" width="96%" />
</p>

Selected headline results across `5,870` main-study documents. Full Tables 1 to 10 appear in [`paper/main.pdf`](paper/main.pdf) and [`results/main_analysis_results.json`](results/main_analysis_results.json).

| Experiment & Stratum | Docs (`H/AI`) | Pangram FPR | Pangram FNR (S / A) | Sapling FNR (S / A) | Sapling AUROC | DetectRL-X AUROC |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `RQ1 C1` Supported Latin (`en, es, fr`) | `120 / 360` | `0.00%` | `0.00% / 0.00%` | `0.00% / 0.00%` | `1.0000` | `0.9982` |
| `RQ1 C3` Unsupported Latin (`id, sw, fil`) | `150 / 360` | `0.00%` | `0.00% / 0.00%` | `36.67% / 0.83%` | `0.9848` | `0.8702` |
| `RQ1 C4` Tamil (`tam_Taml`, `3.606` tok/w) | `50 / 120` | `0.00%` | **`20.00% / 2.50%`** | `100.0% / 100.0%` | `0.8230` | `0.9424` |
| `RQ1 C4` Telugu (`tel_Telu`, `3.744` tok/w) | `50 / 120` | `0.00%` | **`46.67% / 13.33%`** | `100.0% / 92.50%` | `0.9535` | `0.9453` |
| `RQ2 M2` Code-Switch (`4` supported pairs) | `400 / 400` | `0.00%` | `0.00% / 0.00%` | `2.25% / 0.00%` | `1.0000` | `0.9544` |
| `RQ2 M3` Primary Romanized (`hi, ur, bn`) | `300 / 300` | `0.00%` | `5.00% / 4.33%` | **`97.33% / 67.67%`** | **`0.9645`** | `0.5959` |

---

## Quickstart

Requires Python 3.10+ and [`uv`](https://docs.astral.sh/uv/).

```bash
# 1. Install pinned environment
uv sync --extra dev

# 2. Run unit tests and lint checks
uv run pytest -q
uv run ruff check src scripts tests

# 3. Verify every formatted table cell and sanitization rule against locked results
uv run python scripts/03_verify_paper_tables.py

# 4. Run fast local sanity check for hygiene, CMI, TOST/Holm, and FE regression
uv run python scripts/00_sanity.py
```

For corpus provenance, SHA-256 locks, and LaTeX build instructions, see [`docs/REPRODUCTION.md`](docs/REPRODUCTION.md). For module layout and result schemas, see [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

---

## Repository Structure

```text
├── assets/                       # 1600x900 brand poster and headline figure SVG
├── configs/                      # Pre-specified study manifests and SHA-256 locks
├── docs/                         # Codebase documentation (ARCHITECTURE.md, REPRODUCTION.md)
├── paper/                        # LaTeX source (main.tex, references.bib, main.pdf, arXiv bundle)
├── results/                      # Locked aggregate JSONs and numeric NLL controls (zero raw corpus texts)
├── scripts/                      # Deterministic sanity, linting, asset-building, and table-verification CLIs
├── src/multilingual_detection/   # Core package (hygiene, CMI, TOST/Holm, FE regression, schemas)
└── tests/                        # Pytest suite verifying math, script punctuation, and locked artifacts
```

---

## Citation

```bibtex
@misc{khan2026monolingual,
  title         = {Beyond the Monolingual Benchmark: A Descriptive Audit of Multilingual Detector Labels, Span Boundaries, and Partial-Edit Recovery},
  author        = {Khan, Mohammed Sameer},
  year          = {2026},
  howpublished  = {Reverie Mode Tier 1 Lab Note RM-AI-DET-001},
  url           = {https://reveriemode.org/research/ai-detection/001-beyond-monolingual-benchmark}
}
```

## License

MIT License. See [`LICENSE`](LICENSE).
