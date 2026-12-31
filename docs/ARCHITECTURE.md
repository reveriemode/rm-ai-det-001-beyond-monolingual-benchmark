# Codebase Architecture

Engineering reference for `multilingual_detection` (`RM-AI-DET-001`). For full paper prose, see [`paper/main.pdf`](../paper/main.pdf). For a plain-English visual walkthrough and interactive course, visit [reveriemode.org/research/ai-detection/001-beyond-monolingual-benchmark/course](https://reveriemode.org/research/ai-detection/001-beyond-monolingual-benchmark/course).

---

## 1. Package Map (`src/multilingual_detection/`)

| Module | Responsibility | Key Entry Points |
| :--- | :--- | :--- |
| `hygiene.py` | Deterministic Unicode NFC normalization, script-ratio checks across eight alphabets, multilingual sentence splitting (`.`, `?`, `!`, `U+0964`, `U+0965`, `U+06D4`), Gamback and Das (2016) CMI, Romanized South Asian quality filters, and per-host domain caps. | `LintResult`, `normalize_nfc`, `words_whitespace`, `pangram_credits`, `split_sentences_multilingual`, `check_script_ratio`, `compute_cmi`, `validate_romanized_south_asian`, `lint_document`, `check_batch_domain_caps` |
| `stats.py` | Commercial verdict parsers (`Pangram 4.2`, `Sapling`), `10^-4` floor clamping prior to rank transforms, Wilson 95% CIs, exact tie-aware Mann-Whitney bootstrap AUROC CIs, cluster bootstrap rate CIs, Schuirmann `+/- 5 pp` TOST equivalence tests, Holm-Bonferroni step-down correction, and within-group fixed-effects Pearson `r`. | `is_pg_strict_ai`, `is_pg_any_ai`, `is_sp_strict_ai`, `is_sp_any_ai`, `clamp_floor`, `wilson_ci95`, `safe_auroc`, `bootstrap_auroc_ci95`, `cluster_bootstrap_rate_ci95`, `two_prop_contrast_and_tost`, `apply_holm_bonferroni`, `within_group_fixed_effects_r` |
| `schemas.py` | Effective encoder window-budget helper (`W_eff = S / phi`), ASCII vs. South Asian sentence-stop predicates, and typed loaders for the frozen aggregate result JSONs and word-initial NLL control rows. | `StudyResults`, `effective_words_per_window`, `is_ascii_sentence_stop`, `is_non_ascii_south_asian_stop`, `load_main_results`, `load_kill_test_report`, `load_word_initial_controls` |

---

## 2. Deterministic Scripts (`scripts/`)

| Script | Purpose | Runtime |
| :--- | :--- | :--- |
| `00_sanity.py` | Fast `$0` check of multilingual punctuation splitting, CMI math, TOST/Holm statistics, `10^-4` clamping, fixed-effects regression, and locked JSON counts. | `< 1s` |
| `01_prose_lint.py` | Command-line validator running `lint_document` and `check_batch_domain_caps` over a JSONL passage file. | `< 1s` |
| `02_make_assets.py` | Generates `assets/fig_multilingual_gaps.svg` and `results/site_interactive_data.json` directly from `results/main_analysis_results.json`. | `< 1s` |
| `03_verify_paper_tables.py` | Verifies formatted cells across `paper/main.tex` Tables 1 to 10, Abstract, affiliation metadata, and public-release sanitization rules against `results/`. | `< 1s` |

---

## 3. Data and Licensing Boundary (`results/`)

To respect third-party corpus terms (including `CC BY-NC-SA 4.0` on `XL-Sum` BBC articles and `ODC-By 1.0` / `CC BY-SA 4.0` archival slices) and keep the repository lightweight, `results/` stores only locked aggregate statistics and per-document numeric NLL summaries:

- `results/main_analysis_results.json`: Locked statistical output across all `5,870` main documents (`15` RQ1 partitions, `12` RQ2 partitions, `1,290` RQ3 host-paired triads, `RQ4` window sweeps and switch-point NLL profiles, `37` Holm/TOST contrasts, and post-hoc audits).
- `results/main_tables_summary.md`: Human-readable Markdown summary of headline RQ1 to RQ4 tables.
- `results/kill_test/report.json` and `results/kill_test/report.md`: Frozen `240`-document feasibility pre-study metrics (`190` native AI + `50` pre-2022 code-switched and `Google Dakshina` Romanized humans).
- `results/qwen3_word_initial_control.jsonl`: Numeric word-initial and intra-word NLL controls across `520` strided documents (zero raw corpus prose).
- `results/site_interactive_data.json`: Compact real-data JSON payload powering the interactive explorer on `reveriemode.org`.
