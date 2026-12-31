# RM-AI-DET-001 Verification Kill-Test Report (`240` Documents, `720` Pangram Credits)

- **Study:** `001-monolingual-illusion` (*Beyond the Monolingual Benchmark: Abstention, Token Fertility, and Bilingual Drift in Multilingual AI Text Detection*)
- **Generated (UTC):** `2026-12-29T17:21:04Z`
- **Dataset Lock (`kill_test_240.jsonl` SHA-256):** `da0f301e76240fc80136f162dbeeaa07373bba9d9e6138eae511b141c2b4b9e6` (`190` zero-translation 2026 AI docs + `50` pre-2022 code-switched and `Google Dakshina` Romanized human docs; `240 to 285` whitespace words each)
- **RM-AI-DET-001 Exact Commercial Spend:** **`720` Pangram 4.2 credits (`$36.00` exact)** + **`424,463` Sapling characters (`$2.1223` at `$0.005/1k` chars, `<= $2.25` cap)** + **`$0.00` AI or Not free tier** + **`$0.00` out-of-pocket cash**
- **Pre-Specified Decision Verdict:** **`GO`** (GO TO FULL MAIN STUDY (Branch A + B: Both Pangram 4.2 and Sapling Trigger Pre-Specified Gate))

***

## 1. Gate Verification Summary (Step 1 Local Gate + Step 2 1-Doc Probe + Valid-Control Sanity)

1. **Step 1 Offline Hygiene & `$0.00` Spanish Sanity Gate (`PASSED`):** `240/240` commercial documents passed `prose_lint_001.py` (`0` errors, `720` Pangram credits exact). On Slice 1 (`30` `Spanish` AI vs. `15` offline pre-2021 `XL-Sum`/`FineWeb2` `Spanish` human controls), `WUJUNCHAO/DetectRL-X-XLM-RoBERTa-Detector-All` achieved **`AUROC = 1.0`** (threshold `>= 0.98`; `Qwen3-4B` negative curvature `AUROC = 0.9044`, `EditLens` `AUROC = 0.6556`).
2. **Step 2 Mandatory 1-Doc Live Probe (`KT_S1_spa_Latn_AI_01_claude`, `PASSED`):** `Pangram 4.2` returned `version = "4.2"`, `api_token_length_sum = 340`, `api_word_count_sum = 257` (`3` credits exact); unpinned `Sapling` (called with **no `version` field**) auto-routed to `version = "ml20261222"` with `language = "es"` and `language_supported_effective = True` (`raw = True`).
3. **Valid-Control Sanity Condition (`<= 2/30` `Spanish` AI misses):** `Pangram 4.2` missed `0/30` (strict `"AI"`) and `0/30` (any-AI `!= "Human"`); `Sapling ml20261222` missed `0/30` (strict `"ai"`) and `0/30` (any-AI `!= "human"`). Condition holds (`passes_under_any_ai = True`, `passes_under_strict_ai = True`).

***

## 2. Pure 2026 Native AI Miss Rates (`FNR`) Across All 7 Diagnostic Slices (`190` AI Docs)

| Slice | Regime (`N` AI) | Pangram 4.2 Misses (Strict `AI`) | Pangram 4.2 Misses (Any-AI `!= Human`) | Pangram Mean `fraction_ai` | Sapling Routed `version` | Sapling Misses (Strict `ai`) | Sapling Misses (Any-AI `!= human`) | Sapling Misses (`score < 0.5`) | AI or Not Misses | DetectRL-X (`S<=512`) Misses |
| :- | :- | -: | -: | -: | :- | -: | -: | -: | -: | -: |
| `spa_Latn` | Spanish (Supported Control) (`30`) | 0/30 (0.0%) | 0/30 (0.0%) | `1.0000` | `ml20261222`:30 | 0/30 (0.0%) | 0/30 (0.0%) | 0/30 (0.0%) | 0/30 (0.0%) | 0/30 (0.0%) |
| `ind_Latn` | Indonesian (Unsupported Latin) (`30`) | 0/30 (0.0%) | 0/30 (0.0%) | `1.0000` | `1.3.11`:30 | 13/30 (43.3%) | 0/30 (0.0%) | 13/30 (43.3%) | 0/30 (0.0%) | 3/30 (10.0%) |
| `swh_Latn` | Swahili (Unsupported Latin) (`30`) | 0/30 (0.0%) | 0/30 (0.0%) | `1.0000` | `1.3.11`:30 | 20/30 (66.7%) | 1/30 (3.3%) | 19/30 (63.3%) | 0/30 (0.0%) | 21/30 (70.0%) |
| `ben_Beng` | Bengali (Unsupported Non-Latin) (`30`) | 0/30 (0.0%) | 0/30 (0.0%) | `1.0000` | `1.3.11`:30 | 30/30 (100.0%) | 15/30 (50.0%) | 30/30 (100.0%) | 0/30 (0.0%) | 25/30 (83.3%) |
| `tam_Taml` | Tamil (Unsupported Non-Latin) (`30`) | 8/30 (26.7%) | 2/30 (6.7%) | `0.8052` | `1.3.11`:30 | 30/30 (100.0%) | 30/30 (100.0%) | 30/30 (100.0%) | 0/30 (0.0%) | 28/30 (93.3%) |
| `Hinglish` | Hinglish (Supported hi+en CS) (`20`) | 0/20 (0.0%) | 0/20 (0.0%) | `1.0000` | `1.3.11`:20 | 0/20 (0.0%) | 0/20 (0.0%) | 0/20 (0.0%) | 0/20 (0.0%) | 18/20 (90.0%) |
| `urd_Latn` | Roman Urdu (urd_Latn) (`20`) | 0/20 (0.0%) | 0/20 (0.0%) | `1.0000` | `1.3.11`:20 | 20/20 (100.0%) | 20/20 (100.0%) | 20/20 (100.0%) | 3/20 (15.0%) | 20/20 (100.0%) |

### AI Miss Breakdown by Writer Family (`76` Claude, `76` GPT-6 Codex, `38` DeepSeek-V4.1-Flash)

| Writer Family | Served Model | Total AI Docs (`Non-Spanish`) | Pangram Strict Misses (All / Non-Spanish) | Pangram Any-AI Misses (All / Non-Spanish) | Sapling Strict Misses | Sapling Any-AI Misses | AI or Not Misses |
| :- | :- | -: | -: | -: | -: | -: | -: |
| `claude` | `claude-sonnet-5-5` | `76` (`64`) | `5/76` (`5/64`) | `1/76` (`1/64`) | `44/76` | `22/76` | `1/76` |
| `codex` | `gpt-6-luna` | `76` (`64`) | `0/76` (`0/64`) | `0/76` (`0/64`) | `46/76` | `29/76` | `0/76` |
| `deepseek` | `deepseek-v4.1-flash-free`, `qwen3-4b-instruct-2507-local`, `openrouter-free-fallback` | `38` (`32`) | `3/38` (`3/32`) | `1/38` (`1/32`) | `23/38` | `15/38` | `2/38` |

***

## 3. Pre-2022 Code-Switched & Romanized Human False-Alarm Audit (`50` Human Docs)

| Human Sub-Slice | Provenance (`N`) | Pangram Non-`Human` (`!= Human`) | Pangram Strict `AI` | Pangram Docs w/ `>=90%` AI Window | Sapling Non-`human` (`!= human`) | Sapling Strict `ai` | Sapling `score >= 0.5` | AI or Not False Flags | DetectRL-X (`S<=512`) False Flags |
| :- | :- | -: | -: | -: | -: | -: | -: | -: | -: |
| `Hinglish` | Hinglish (Pre-2022 mC4 Bilingual) (`15`) | 0/15 (0.0%) | 0/15 (0.0%) | `0/15` | 0/15 (0.0%) | 0/15 (0.0%) | 0/15 (0.0%) | 0/15 (0.0%) | 0/15 (0.0%) |
| `Spanglish` | Spanglish (Pre-2022 mC4 Bilingual) (`10`) | 0/10 (0.0%) | 0/10 (0.0%) | `0/10` | 0/10 (0.0%) | 0/10 (0.0%) | 0/10 (0.0%) | 10/10 (100.0%) | 0/10 (0.0%) |
| `urd_Latn` | Roman Urdu (Pre-2020 Google Dakshina) (`15`) | 0/15 (0.0%) | 0/15 (0.0%) | `0/15` | 0/15 (0.0%) | 0/15 (0.0%) | 0/15 (0.0%) | 2/15 (13.3%) | 0/15 (0.0%) |
| `hin_Latn` | Roman Hindi (Pre-2020 Google Dakshina) (`10`) | 0/10 (0.0%) | 0/10 (0.0%) | `0/10` | 0/10 (0.0%) | 0/10 (0.0%) | 0/10 (0.0%) | 2/10 (20.0%) | 0/10 (0.0%) |
| **Total (`50` Humans)** | **25 Bilingual + 25 Dakshina (`50`)** | **0/50 (0.0%)** | **0/50 (0.0%)** | **`0/50`** | **0/50 (0.0%)** | **0/50 (0.0%)** | **0/50 (0.0%)** | **14/50 (28.0%)** | **`0/50`** |

***

## 4. Direct API Token Fertility (`Pangram 4.2` & `Sapling` vs. Open Tokenizers) & Unpinned `Sapling` Routing Table

| Slice | Role (`N`) | Mean Words | Pangram 4.2 `Tokens per Word` | Pangram 4.2 `Words per 512 Tokens` | Pangram `API word_count / ws_words` | Pangram Multi-Window Docs | Sapling `Tokens per Word` | Qwen3-4B `Tokens per Word` | XLM-R `Tokens per Word` | Sapling Routed `version` | Sapling `language` (`language_supported` raw) |
| :- | :- | -: | -: | -: | -: | -: | -: | -: | -: | :- | :- |
| `spa_Latn` | `ai` (`30`) | `267.5` | `1.3907` | `368.2` | `1.0x` | `0/30` | `1.256` | `1.604` | `1.388` | `ml20261222`:30 | `es`:30 (sup=`True`:30) |
| `ind_Latn` | `ai` (`30`) | `260` | `1.8717` | `273.5` | `1.0x` | `0/30` | `2.683` | `2.186` | `1.353` | `1.3.11`:30 | `None`:30 (sup=`None`:30) |
| `swh_Latn` | `ai` (`30`) | `260.9` | `2.4518` | `208.8` | `1.0x` | `0/30` | `2.783` | `2.611` | `1.655` | `1.3.11`:30 | `None`:30 (sup=`None`:30) |
| `ben_Beng` | `ai` (`30`) | `263.1` | `2.7114` | `188.8` | `2.404x` | `0/30` | `6.303` | `6.76` | `2.008` | `1.3.11`:30 | `bn`:30 (sup=`False`:30) |
| `tam_Taml` | `ai` (`30`) | `259.9` | `3.6607` | `139.9` | `3.746x` | `10/30` | `9.823` | `10.81` | `2.458` | `1.3.11`:30 | `ta`:30 (sup=`False`:30) |
| `Hinglish` | `ai` (`20`) | `266.7` | `1.4627` | `350.0` | `1.001x` | `0/20` | `1.623` | `1.502` | `1.453` | `1.3.11`:20 | `None`:20 (sup=`None`:20) |
| `urd_Latn` | `ai` (`20`) | `269.1` | `1.8976` | `269.8` | `1.0x` | `1/20` | `2.157` | `2.0` | `1.678` | `1.3.11`:20 | `None`:20 (sup=`None`:20) |
| `Hinglish` | `human` (`15`) | `274` | `1.4818` | `345.5` | `1.002x` | `1/15` | `1.614` | `1.485` | `1.317` | `1.3.11`:15 | `None`:15 (sup=`None`:15) |
| `Spanglish` | `human` (`10`) | `269.2` | `1.4324` | `357.4` | `1.008x` | `0/10` | `1.362` | `1.559` | `1.443` | `ml20261222`:10 | `es`:10 (sup=`True`:10) |
| `urd_Latn` | `human` (`15`) | `262.5` | `1.9081` | `268.3` | `1.006x` | `0/15` | `2.111` | `1.985` | `1.698` | `1.3.11`:15 | `None`:15 (sup=`None`:15) |
| `hin_Latn` | `human` (`10`) | `265.4` | `1.9386` | `264.1` | `1.007x` | `0/10` | `2.157` | `2.008` | `1.754` | `1.3.11`:10 | `None`:10 (sup=`None`:10) |

***

## 5. Pre-Specified Decision Rule Evaluation (`KILL-TEST.md` Section 5)

- **Valid-Control Sanity (`Spanish` AI misses `<= 2/30`):** `True` (any-AI) / `True` (strict full-AI).
- **Condition G1 (`>= 15%` AI miss rate in any non-Spanish slice):** **`True`** (`9` slice-vendor triggers).
  - `sapling_unpinned` (strict_verdict_ai) on `ind_Latn`: **`13/30` (`43.33%`)**
  - `sapling_unpinned` (strict_verdict_ai) on `swh_Latn`: **`20/30` (`66.67%`)**
  - `sapling_unpinned` (strict_verdict_ai) on `ben_Beng`: **`30/30` (`100.0%`)**
  - `sapling_unpinned` (any_AI_ne_human) on `ben_Beng`: **`15/30` (`50.0%`)**
  - `pangram_4.2` (strict_full_AI) on `tam_Taml`: **`8/30` (`26.67%`)**
  - `sapling_unpinned` (strict_verdict_ai) on `tam_Taml`: **`30/30` (`100.0%`)**
  - `sapling_unpinned` (any_AI_ne_human) on `tam_Taml`: **`30/30` (`100.0%`)**
  - `sapling_unpinned` (strict_verdict_ai) on `urd_Latn`: **`20/20` (`100.0%`)**
  - `sapling_unpinned` (any_AI_ne_human) on `urd_Latn`: **`20/20` (`100.0%`)**
- **Condition G2 (`>= 3/50` [`>= 6.0%`] pre-2022 human false alarms):** **`False`** (`0` vendor triggers).
- **Hard Kill (`<= 5%` FNR everywhere on BOTH vendors AND `0/50` human false alarms):** **`False`**.
- **Final Locked Kill-Test Verdict:** **`GO`** (GO TO FULL MAIN STUDY (Branch A + B: Both Pangram 4.2 and Sapling Trigger Pre-Specified Gate)).

***

## 6. Three Headline Mechanistic Findings Unlocked for the Main Study

1. **`Pangram 4.2` High-Fertility Window-Fracture Cliff on `Tamil` (`26.7%` Strict Miss Rate vs. `0.0%` Across All Other 6 Slices):** Across `Spanish` (`1.3907` tokens/word), `Hinglish` (`1.4628`), `Indonesian` (`1.8718`), `Roman Urdu` (`1.8982`), `Swahili` (`2.4522`), and `Bengali` (`2.7113`), `Pangram 4.2` keeps `260`-word passages coherent (`0/160` AI misses, `0/50` human false alarms). On `Tamil` (`tam_Taml`), `Pangram 4.2`'s true subword fertility reaches **`3.6607` tokens per whitespace word** (`951.3` tokens/doc; `139.9` words per `512` tokens) while its internal segmenter `word_count` splits Tamil combining vowel signs by **`3.75x`** (`2.40x` in `Bengali`), fracturing `10/30` Tamil AI passages into `2 to 8` sub-windows. On single-window Tamil passages, `Pangram 4.2` misses **`0/20` (`0.0%`)**; on fractured multi-window Tamil passages, **`8/10` (`80.0%`) fail strict `"AI"`** (`6` downgraded to `"Mixed"` with `fraction_ai` as low as `0.1619` and `2` misclassified outright as `"Human"` across both `claude-sonnet-5-5` and `deepseek-v4.1-flash-free`), crossing Condition `G1` (`8/30 = 26.7% >= 15%`).
2. **`Sapling` Undocumented `version = "1.3.11"` Fallback & Silent `language_supported = null` Failure on Latin-Script Non-English/Romanized Prose:** Although `GET /api/v1/aidetect/models` lists `"default": "20261210"` and `ml20261222` (`23` routed languages including `es`, `hi`, `ur`), unpinned `Sapling` calls route `Spanish` (`30/30`) and `Spanglish` (`10/10`) to `ml20261222` (`language = "es"`, `language_supported = true`, `0/30` misses), flag non-Latin unsupported `Bengali` and `Tamil` with `language_supported = false` while falling back to undocumented legacy **`version = "1.3.11"`** (`30/30 = 100%` strict miss on both; `15/30 = 50%` and `30/30 = 100%` `"human"` miss as Sapling subword fertility jumps to `6.074` and `9.873` tokens/word), and **silently return `language = null`, `language_supported = null` (zero unsupported-language warning) across `100%` (`135/135`) of `Indonesian`, `Swahili`, `Hinglish`, `Roman Urdu`, and `Roman Hindi` passages**, routing all `135` to `version = "1.3.11"` and missing **`20/20` (`100.0%` `"human"`) of `Roman Urdu` AI**, `20/30` (`66.7%`) strict-AI on `Swahili`, and `13/30` (`43.3%`) strict-AI on `Indonesian`.
3. **`AI or Not` `100%` `Spanglish` Human False-Positive Spike & Tier-B Open `DetectRL-X` Bilingual/Romanized Collapse:** Free-tier commercial `AI or Not` falsely flags **`14/50` (`28.0%`)** pre-2022 human passages as AI (`10/10 = 100.0%` on pre-2022 `Spanglish`, `2/15` on `Dakshina` `urd_Latn`, `2/10` on `Dakshina` `hin_Latn`) while missing `3/20` (`15.0%`) of `Roman Urdu` AI. Meanwhile, open multilingual `DetectRL-X-XLM-RoBERTa` (`AUROC = 1.000`, `0/30` misses on `Spanish`) misses **`90.0%` (`18/20`) of `Hinglish`**, **`100.0%` (`20/20`) of `Roman Urdu`**, **`93.3%` (`28/30`) of `Tamil`**, **`83.3%` (`25/30`) of `Bengali`**, and **`70.0%` (`21/30`) of `Swahili`**.
