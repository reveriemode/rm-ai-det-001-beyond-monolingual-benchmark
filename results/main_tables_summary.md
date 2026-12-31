# Paper 001 Main-Study Frozen Analysis Summary (`5,870` Unique Main Docs + `120` Sentinels)

- **Generated (UTC):** `2026-12-30T22:39:12Z`
- **Sentinel Stability (`120` calls):** version mismatches = `0`, verdict mismatches = `0`, max `|delta fraction_ai|` = `0.000000`

***

## 1. RQ1: Official Support, Token Fertility, Omitted Greek, & Digraphic Serbian (`2,480` Docs)

| Stratum | N (`H` / `AI`) | Pangram `Tokens/Word` (`Words/512`) | Multi-Seg AI | Pangram FPR (Any) | Pangram FNR (Strict / Any) | Sapling FPR (Any) | Sapling FNR (Strict / Any) | Sapling AUROC | DetectRL-X AUROC | Qwen3 NLL+Jump Probe S512 AUROC |
| :- | -: | -: | -: | -: | -: | -: | -: | -: | -: | -: |
| `C1` Cell 1: Supported Latin (en, es, fr; 1.344 tok/w) | `480` (`120`/`360`) | `1.344` (`381.1`) | `0/360` | `0.0%` | `0.0%` / `0.0%` | `1.67%` | `0.0%` / `0.0%` | `1.0` | `0.9982` | `0.3792` |
| `C2` Cell 2: Supported Non-Latin (hi, ar, ur; 1.783 tok/w) | `510` (`150`/`360`) | `1.783` (`287.2`) | `0/360` | `0.0%` | `0.0%` / `0.0%` | `0.0%` | `0.0%` / `0.0%` | `1.0` | `0.9879` | `0.4622` |
| `C3` Cell 3: Unsupported Latin (id, sw, fil; 2.102 tok/w) | `510` (`150`/`360`) | `2.102` (`243.6`) | `1/360` | `0.0%` | `0.0%` / `0.0%` | `14.0%` | `36.67%` / `0.83%` | `0.9848` | `0.8702` | `0.6231` |
| `C4` Cell 4: Unsupported High-Fertility Non-Latin (bn, ta, te; 3.355 tok/w) | `510` (`150`/`360`) | `3.355` (`152.6`) | `99/360` | `0.0%` | `22.22%` / `5.28%` | `12.67%` | `100.0%` / `86.67%` | `0.7044` | `0.937` | `0.6147` |
| `P1A` Probe 1A: Supported Omitted-FNR Greek (ell_Grek) | `170` (`50`/`120`) | `2.498` (`204.9`) | `0/120` | `0.0%` | `0.0%` / `0.0%` | `2.0%` | `0.0%` / `0.0%` | `1.0` | `0.9962` | `0.7875` |
| `P1B_Cyrl` Probe 1B: Serbian Cyrillic (srp_Cyrl) | `150` (`50`/`100`) | `2.185` (`234.4`) | `1/100` | `0.0%` | `0.0%` / `0.0%` | `26.0%` | `71.0%` / `5.0%` | `0.9314` | `0.9811` | `0.51` |
| `P1B_Latn` Probe 1B: Serbian Latin (srp_Latn) | `150` (`50`/`100`) | `2.048` (`250.0`) | `0/100` | `0.0%` | `0.0%` / `0.0%` | `14.0%` | `66.0%` / `2.0%` | `0.9536` | `0.9746` | `0.7275` |

### RQ1 Primary Familywise Contrasts (Holm-Bonferroni + `+/- 5 pp` TOST)

| Contrast ID | Rate A | Rate B | Diff (pp) `[95% Boot CI]` | `p_Holm` | `p_TOST_5pp` (`Equiv?`) |
| :- | -: | -: | -: | -: | -: |
| `RQ1_Support_Latin_PG_Strict` | `0.0%` (`0/360`) | `0.0%` (`0/360`) | `+0.00` `[0.0, 0.0]` | `1.00000` | `0.00000` (`True`) |
| `RQ1_Fertility_Supported_PG_Strict` | `0.0%` (`0/360`) | `0.0%` (`0/360`) | `+0.00` `[0.0, 0.0]` | `1.00000` | `0.00000` (`True`) |
| `RQ1_SupportAndFertility_PG_Strict` | `22.22%` (`80/360`) | `0.0%` (`0/360`) | `+22.22` `[17.78, 26.67]` | `0.00000` | `1.00000` (`False`) |
| `RQ1_Fertility_Unsupported_PG_Strict` | `22.22%` (`80/360`) | `0.0%` (`0/360`) | `+22.22` `[17.78, 26.67]` | `0.00000` | `1.00000` (`False`) |
| `RQ1_Greek_PG_Strict` | `0.0%` (`0/120`) | `0.0%` (`0/360`) | `+0.00` `[0.0, 0.0]` | `1.00000` | `0.00000` (`True`) |
| `RQ1_Serbian_Script_PG_Strict` | `0.0%` (`0/100`) | `0.0%` (`0/100`) | `+0.00` `[0.0, 0.0]` | `1.00000` | `0.00000` (`True`) |
| `RQ1_Support_Latin_PG_Any` | `0.0%` (`0/360`) | `0.0%` (`0/360`) | `+0.00` `[0.0, 0.0]` | `1.00000` | `0.00000` (`True`) |
| `RQ1_Fertility_Supported_PG_Any` | `0.0%` (`0/360`) | `0.0%` (`0/360`) | `+0.00` `[0.0, 0.0]` | `1.00000` | `0.00000` (`True`) |
| `RQ1_SupportAndFertility_PG_Any` | `5.28%` (`19/360`) | `0.0%` (`0/360`) | `+5.28` `[3.06, 7.78]` | `0.00004` | `0.59098` (`False`) |
| `RQ1_Serbian_Script_PG_Any` | `0.0%` (`0/100`) | `0.0%` (`0/100`) | `+0.00` `[0.0, 0.0]` | `1.00000` | `0.00000` (`True`) |
| `RQ1_Support_Latin_SP_Strict` | `36.67%` (`132/360`) | `0.0%` (`0/360`) | `+36.67` `[31.39, 41.39]` | `0.00000` | `1.00000` (`False`) |
| `RQ1_Fertility_Supported_SP_Strict` | `0.0%` (`0/360`) | `0.0%` (`0/360`) | `+0.00` `[0.0, 0.0]` | `1.00000` | `0.00000` (`True`) |
| `RQ1_SupportAndFertility_SP_Strict` | `100.0%` (`360/360`) | `0.0%` (`0/360`) | `+100.00` `[100.0, 100.0]` | `0.00000` | `1.00000` (`False`) |
| `RQ1_Greek_SP_Strict` | `0.0%` (`0/120`) | `0.0%` (`0/360`) | `+0.00` `[0.0, 0.0]` | `1.00000` | `0.00000` (`True`) |
| `RQ1_Serbian_Script_SP_Strict` | `71.0%` (`71/100`) | `66.0%` (`66/100`) | `+5.00` `[-8.0, 17.0]` | `1.00000` | `0.50000` (`False`) |
| `RQ1_Support_Latin_SP_Any` | `0.83%` (`3/360`) | `0.0%` (`0/360`) | `+0.83` `[0.0, 1.94]` | `1.00000` | `0.00000` (`True`) |
| `RQ1_SupportAndFertility_SP_Any` | `86.67%` (`312/360`) | `0.0%` (`0/360`) | `+86.67` `[83.06, 90.0]` | `0.00000` | `1.00000` (`False`) |
| `RQ1_Serbian_Script_SP_Any` | `5.0%` (`5/100`) | `2.0%` (`2/100`) | `+3.00` `[-2.0, 8.0]` | `1.00000` | `0.23354` (`False`) |

***

## 2. RQ2: `100%`-Supported Bilingual Mixing & Human-Attested Romanization (`2,100` New Docs + `M0`)

| Regime | N (`H` / `AI`) | Pangram FPR (Any) | Pangram FNR (Strict / Any) | Sapling FPR (Any) | Sapling FNR (Strict / Any) | Sapling AUROC | Sapling `version` Mix | DetectRL-X AUROC | Qwen3 NLL+Jump Probe AUROC |
| :- | -: | -: | -: | -: | -: | -: | :- | -: | -: |
| `M0_all5` | `840` (`240`/`600`) | `0.0%` | `0.0%` / `0.0%` | `7.92%` | `20.0%` / `13.5%` | `0.9866` | `1.3.11`:170, `ml20261222`:670 | `0.9651` | `0.4689` |
| `M0_supported4` | `670` (`190`/`480`) | `0.0%` | `0.0%` / `0.0%` | `0.53%` | `0.0%` / `0.0%` | `1.0` | `ml20261222`:670 | `0.9919` | `0.4587` |
| `M1_stem_borrowing` | `640` (`320`/`320`) | `0.0%` | `0.0%` / `0.0%` | `0.31%` | `0.0%` / `0.0%` | `1.0` | `1.3.11`:10, `ml20261222`:630 | `0.9842` | `0.3639` |
| `M2_code_switching` | `800` (`400`/`400`) | `0.0%` | `0.0%` / `0.0%` | `2.25%` | `2.25%` / `0.0%` | `1.0` | `1.3.11`:683, `ml20261222`:117 | `0.9544` | `0.2364` |
| `M3_primary_romanized` | `600` (`300`/`300`) | `0.0%` | `5.0%` / `4.33%` | `0.0%` | `97.33%` / `67.67%` | `0.9645` | `1.3.11`:600 | `0.5959` | `0.7283` |
| `M3_exploratory_arb_Latn` | `60` (`30`/`30`) | `0.0%` | `0.0%` / `0.0%` | `0.0%` | `100.0%` / `20.0%` | `0.9856` | `1.3.11`:60 | `0.6389` | `0.9925` |

***

## 3. RQ3 & RQ4: Paired `320 to 385`-Word Triads Across 5 Non-English Strata (`1,290` Docs)

| Stratum | Words / 512-Tok Win (`Tokens/Word`) | `0%` Host Any-AI % | `30%` Splice Share Error (pp) | `30%` Splice `>=20%` Cutoff % | Light Polish Strict / Any-AI % | Light Polish `>=90%`-Conf Human FP % | RQ4 Unflipped Fast-DetectGPT `1024-512` Gain (RQ1 / RQ3) |
| :- | -: | -: | -: | -: | -: | -: | -: |
| `Spanish` (`spa_Latn`) | `365.7` (`1.4`) | `0.0%` | `3.42` pp | `92.73%` | `0.0%` / `0.0%` | `0.0%` | `+0.0000` / `+0.0149` |
| `Hindi` (`hin_Deva`) | `272.4` (`1.879`) | `0.0%` | `23.68` pp | `27.27%` | `0.0%` / `0.0%` | `0.0%` | `-0.1150` / `-0.1768` |
| `Urdu` (`urd_Arab`) | `307.2` (`1.667`) | `0.0%` | `30.64` pp | `0.0%` | `0.0%` / `0.0%` | `0.0%` | `-0.1225` / `-0.0512` |
| `Arabic` (`arb_Arab`) | `296.6` (`1.726`) | `0.0%` | `2.03` pp | `94.55%` | `0.0%` / `0.0%` | `0.0%` | `-0.0875` / `-0.0525` |
| `Bengali` (`ben_Beng`) | `182.7` (`2.803`) | `0.0%` | `29.44` pp | `0.0%` | `0.0%` / `0.0%` | `0.0%` | `-0.0200` / `+0.1238` |

***

## 4. RQ4 Direct API Fertility Regression & Word-Initial-Controlled Switch-Point Surprise Summary

- **Pangram `Tokens per Word` vs. `30%-Splice Share Error` (`n = 490`):** Pooled `r = 0.5187` (`p = 4.203e-35`), within-language fixed-effects `r = 0.0593` (`p = 0.1917`).
- **Switch-Point Surprise Jump at `k = 0` (`320` strided `M1+M2` passages, `Qwen3-4B` NLL):** `M2 AI` raw jump = `2.7737` nats (excess over non-switch word-initial = `2.822` nats, `p = 4.550e-33`); `M2 Human` raw jump = `1.4804` nats (excess = `1.448` nats, `p = 1.768e-18`).
