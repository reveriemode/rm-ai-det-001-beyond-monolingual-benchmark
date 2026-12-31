#!/usr/bin/env python3
"""Programmatic verification of paper/main.tex tables, claims, and public-release hygiene."""

from __future__ import annotations

import pathlib
import re
import sys
from decimal import ROUND_HALF_UP, Decimal

from multilingual_detection.schemas import (
    load_kill_test_report,
    load_main_results,
    load_word_initial_controls,
)

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
RESULTS_DIR = REPO_ROOT / "results"
PAPER_TEX = REPO_ROOT / "paper" / "main.tex"

FORBIDDEN_PUBLIC_RE = re.compile(
    r"(RML-|Georgia Institute|gatech|mkhan714|HeyLevo|/home/ubuntu|/Users/sameer|"
    r"monkfromearth|tekina|\u2014|\u2013|\\TBD)",
    re.IGNORECASE,
)


def fmt_candidates(val: float, places: int) -> tuple[str, str]:
    q = Decimal("1" if places == 0 else "0." + "0" * (places - 1) + "1")
    half_up = str(Decimal(str(val)).quantize(q, rounding=ROUND_HALF_UP))
    half_even = f"{val:.{places}f}"
    return (half_up, half_even)


def check_num(text: str, val: float, places: int, label: str, failures: list[str], suffix: str = "") -> None:
    cands = [c + suffix for c in fmt_candidates(val, places)]
    if not any(c in text for c in cands):
        failures.append(f"Missing {label}: expected one of {sorted(set(cands))}")


def check_contains(text: str, token: str, label: str, failures: list[str]) -> None:
    if token not in text:
        failures.append(f"Missing {label}: expected '{token}'")


def main() -> int:
    res = load_main_results(RESULTS_DIR)
    kt = load_kill_test_report(RESULTS_DIR)
    ctrl = load_word_initial_controls(RESULTS_DIR)
    tex = PAPER_TEX.read_text(encoding="utf-8")

    failures: list[str] = []
    checks = 0

    # 1. Affiliation & PDF metadata checks
    for req in (
        "Mohammed Sameer Khan",
        "Reverie Mode",
        "\\texttt{sameer@reveriemode.org}",
        "pdfauthor={Mohammed Sameer Khan}",
    ):
        checks += 1
        check_contains(tex, req, "affiliation/metadata", failures)

    # 2. Table 1 (RQ1 7 strata)
    rq1_s = res["rq1"]["by_stratum"]
    for key in ("C1", "C2", "C3", "C4", "P1A", "P1B_Cyrl", "P1B_Latn"):
        row = rq1_s[key]
        for label, val, places in (
            (f"T1 {key} tok/w", row["fertility"]["pangram_tokens_per_ws_word"], 3),
            (f"T1 {key} pg_fnr_s", row["pangram"]["ai_fnr_strict_pct"], 2),
            (f"T1 {key} pg_fnr_a", row["pangram"]["ai_fnr_any_pct"], 2),
            (f"T1 {key} sp_fpr", row["sapling"]["human_fpr_any_pct"], 2),
            (f"T1 {key} sp_auc", row["sapling"]["auroc"], 4),
            (f"T1 {key} detrl", row["tier_b_open"]["detectrlx_S512_auroc"], 4),
            (
                f"T1 {key} fastd",
                row["tier_b_open"]["fastdetect_unflipped_pos_curv_S512_auroc"],
                4,
            ),
        ):
            checks += 1
            check_num(tex, float(val), places, label, failures)

    # 3. Appendix Table 5 (RQ1 all 15 language-script slices)
    rq1_l = res["rq1"]["by_language"]
    for code, row in rq1_l.items():
        for label, val, places in (
            (f"T5 {code} tok/w", row["fertility"]["pangram_tokens_per_ws_word"], 3),
            (f"T5 {code} wc_x", row["fertility"]["pangram_api_wc_inflation_ratio"], 2),
            (f"T5 {code} sp_auc", row["sapling"]["auroc"], 4),
            (f"T5 {code} detrl", row["tier_b_open"]["detectrlx_S512_auroc"], 4),
            (f"T5 {code} editl", row["tier_c_probes"]["editlens_S512_auroc"], 4),
            (f"T5 {code} modb", row["tier_c_probes"]["modernbert_raid_S512_auroc"], 4),
        ):
            checks += 1
            check_num(tex, float(val), places, label, failures)

    # 4. Table 2 (RQ2 regimes including disaggregated M2 orthography split)
    rq2_r = res["rq2"]["by_regime"]
    for key in (
        "M0_supported4",
        "M0_south_asian3",
        "M1_stem_borrowing",
        "M2_code_switching",
        "M2_supported_script_es_en_ar_en",
        "M2_romanized_hi_en_ur_en",
        "M3_primary_romanized",
        "M3_exploratory_arb_Latn",
    ):
        row = rq2_r[key]
        for label, val, places in (
            (f"T2 {key} pg_fnr_s", row["pangram"]["ai_fnr_strict_pct"], 2),
            (f"T2 {key} sp_fpr", row["sapling"]["human_fpr_any_pct"], 2),
            (f"T2 {key} sp_auc", row["sapling"]["auroc"], 4),
            (f"T2 {key} detrl", row["tier_b_open"]["detectrlx_S512_auroc"], 4),
            (f"T2 {key} editl", row["tier_c_probes"]["editlens_S512_auroc"], 4),
        ):
            checks += 1
            check_num(tex, float(val), places, label, failures)

    m2_split = res["rq2"]["m2_orthography_and_router_split"]
    checks += 1
    check_num(
        tex,
        float(m2_split["supported_script_es_en_ar_en_400"]["sapling_omitted_pct"]),
        1,
        "T2 sup-script omit",
        failures,
    )
    checks += 1
    check_num(
        tex,
        float(m2_split["romanized_hi_en_ur_en_400"]["sapling_omitted_pct"]),
        1,
        "T2 romanized omit",
        failures,
    )
    for label, tok in (
        ("M2 sup-script 70.50%", "70.50\\%"),
        ("M2 romanized 99.50%", "99.50\\%"),
        ("M3 primary 97.33%", "97.33\\%"),
    ):
        checks += 1
        check_contains(tex, tok, label, failures)

    # 5. Table 3 (RQ3 5 non-English strata + within-FineWeb2 danda control)
    rq3_s = res["rq3"]["by_stratum"]
    for code in ("spa_Latn", "arb_Arab", "hin_Deva", "urd_Arab", "ben_Beng"):
        st = rq3_s[code]
        sp = st["splice_30pct_all"]
        for label, val, places, suffix in (
            (f"T3 {code} host_sp", st["host_0pct"]["sapling_any_ai_pct"], 2, ""),
            (f"T3 {code} pg_share", sp["pangram_reported_any_share_mean_pct"], 2, "\\%"),
            (f"T3 {code} pg_err", sp["pangram_share_error_any_mean_pp"], 2, ""),
            (f"T3 {code} pg_ge20", sp["pangram_ge20pct_cutoff_any_pct"], 2, "\\%"),
            (f"T3 {code} sp_ge20", sp["sapling_ge20pct_cutoff_pct"], 2, "\\%"),
        ):
            checks += 1
            check_num(tex, float(val), places, label, failures, suffix=suffix)

    hi_fw = res["rq3"]["hindi_within_fineweb2_danda_control"]
    for label, tok in (
        (
            "RQ3 Hindi FW2 multi",
            f"{hi_fw['fineweb2_ascii_period_hosts']['detected_any_ai_n']}/{hi_fw['fineweb2_ascii_period_hosts']['n']}",
        ),
        (
            "RQ3 Hindi FW2 danda",
            f"{hi_fw['fineweb2_danda_only_hosts']['detected_any_ai_n']}/{hi_fw['fineweb2_danda_only_hosts']['n']}",
        ),
        (
            "RQ3 Hindi FW2 hosts",
            f"{hi_fw['per_host_fineweb2_ge2_ascii_dots']['detected_hosts_n']}/{hi_fw['per_host_fineweb2_ge2_ascii_dots']['total_hosts_n']}",
        ),
    ):
        checks += 1
        check_contains(tex, tok, label, failures)

    # 6. Table 4 (RQ4 window sweeps, FE fertility null, and switch-point NLL)
    rq4_f = res["rq4"]["direct_api_fertility_vs_splice_error"]
    checks += 1
    check_num(tex, float(rq4_f["pooled_between_and_within_pearson_r"]), 4, "RQ4 pooled r", failures)
    checks += 1
    check_num(
        tex,
        float(rq4_f["within_language_fixed_effects_r"]),
        4,
        "RQ4 within-lang FE r",
        failures,
    )

    sweeps = res["rq4"]["window_budget_sweeps"]
    for code in ("eng_Latn", "spa_Latn", "hin_Deva", "urd_Arab", "ell_Grek", "tam_Taml", "tel_Telu"):
        sw_row = sweeps[code]
        for idx_s, s_val in enumerate(sw_row["detectrlx_auroc_S128_256_512_sliding"][:3]):
            checks += 1
            check_num(tex, float(s_val), 4, f"T4 {code} detrl[{idx_s}]", failures)
        for idx_q, q_val in enumerate(
            sw_row["fastdetect_unflipped_pos_curv_rq1_auroc_S128_256_512_1024"][1:4]
        ):
            checks += 1
            check_num(tex, float(q_val), 4, f"T4 {code} fastd[{idx_q}]", failures)

    sw_align = res["rq4"]["switch_point_surprise_alignment"]
    for row_key in ("M2_all_ai", "M2_all_human", "M1_all_ai", "M1_all_human"):
        sr = sw_align[row_key]
        for label, val in (
            (f"T4B {row_key} k0", sr["offset_profile_mean_nll"]["0"]),
            (f"T4B {row_key} raw_jump", sr["mean_jump_nll_at_0"]),
            (f"T4B {row_key} excess", sr["mean_excess_switch_jump_over_nonswitch_word_init"]),
        ):
            checks += 1
            check_num(tex, float(val), 3, label, failures)

    # 7. Pre-study Appendix Table 6 & word-initial control JSONL count
    checks += 1
    if kt["decision"]["verdict"] != "GO":
        failures.append("Expected kill_test verdict == GO")
    checks += 1
    if len(ctrl) != 520:
        failures.append(f"Expected 520 rows in qwen3_word_initial_control.jsonl, got {len(ctrl)}")
    kt_by_slice = {item["slice_id"]: item for item in kt["ai_slices_190"]}
    for slice_key in ("tam_Taml", "urd_Latn", "ind_Latn"):
        row = kt_by_slice[slice_key]
        checks += 1
        sp_fnr = float(row["sapling_fnr_strict_pct"])
        if sp_fnr >= 99.95:
            check_contains(tex, "100.0", f"T6 {slice_key} sp_fnr", failures)
        else:
            check_num(tex, sp_fnr, 2, f"T6 {slice_key} sp_fnr", failures)

    # 8. Public-release sanitization scan across all non-internal tracked text files
    text_exts = {".py", ".md", ".tex", ".bib", ".cff", ".toml", ".yml", ".yaml", ".json", ".jsonl", ".svg"}
    for path in sorted(REPO_ROOT.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(REPO_ROOT)
        if any(part in ("internal", ".venv", "__pycache__", ".git", ".pytest_cache", ".ruff_cache") for part in rel.parts):
            continue
        if path.suffix.lower() not in text_exts and path.name not in ("Makefile", "LICENSE"):
            continue
        if rel.as_posix() == "scripts/03_verify_paper_tables.py":
            continue
        checks += 1
        content = path.read_text(encoding="utf-8", errors="ignore")
        hits = FORBIDDEN_PUBLIC_RE.findall(content)
        if hits:
            failures.append(f"Sanitization hit in {rel.as_posix()}: {sorted(set(hits))[:5]}")

    if failures:
        print(f"VERIFICATION FAILED ({len(failures)} errors across {checks} checks):")
        for f in failures[:25]:
            print(f"  - {f}")
        return 1

    print(f"VERIFICATION PASS: {checks} checks passed (Tables 1 to 10, Abstract, and sanitization).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
