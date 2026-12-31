#!/usr/bin/env python3
"""Generate the headline SVG figure and website interactive data payload from locked results."""

from __future__ import annotations

import json
import pathlib
from xml.sax.saxutils import escape

from multilingual_detection.schemas import load_main_results

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
RESULTS_DIR = REPO_ROOT / "results"
ASSETS_DIR = REPO_ROOT / "assets"


def build_headline_svg(res: dict) -> str:
    """Build a crisp two-panel archival SVG figure strictly from main_analysis_results.json."""
    rq3 = res["rq3"]["by_stratum"]
    rq1_s = res["rq1"]["by_stratum"]
    rq1_l = res["rq1"]["by_language"]
    rq2_r = res["rq2"]["by_regime"]

    # Panel A data: RQ3 30% interior AI splices (n = 490)
    splice_rows = [
        ("Spanish", "ASCII '.'", rq3["spa_Latn"]["splice_30pct_all"]),
        ("Arabic", "ASCII '.'", rq3["arb_Arab"]["splice_30pct_all"]),
        ("Hindi", "'.' / U+0964", rq3["hin_Deva"]["splice_30pct_all"]),
        ("Bengali", "U+0964", rq3["ben_Beng"]["splice_30pct_all"]),
        ("Urdu", "U+06D4", rq3["urd_Arab"]["splice_30pct_all"]),
    ]
    hi_ascii_share = float(
        res["rq3"]["posthoc_punctuation_segmentation_audit"]["hin_Deva"][
            "ascii_period_host_ge2_ascii_dots"
        ]["mean_reported_share_pct"]
    )

    # Panel B data: Binary strict-AI miss rates (FNR %)
    binary_rows = [
        (
            "C1 Latin",
            "en, es, fr",
            float(rq1_s["C1"]["pangram"]["ai_fnr_strict_pct"]),
            float(rq1_s["C1"]["sapling"]["ai_fnr_strict_pct"]),
        ),
        (
            "C3 Unsup.",
            "id, sw, fil",
            float(rq1_s["C3"]["pangram"]["ai_fnr_strict_pct"]),
            float(rq1_s["C3"]["sapling"]["ai_fnr_strict_pct"]),
        ),
        (
            "C4 Tamil",
            "3.61 tok/w",
            float(rq1_l["tam_Taml"]["pangram"]["ai_fnr_strict_pct"]),
            float(rq1_l["tam_Taml"]["sapling"]["ai_fnr_strict_pct"]),
        ),
        (
            "C4 Telugu",
            "3.74 tok/w",
            float(rq1_l["tel_Telu"]["pangram"]["ai_fnr_strict_pct"]),
            float(rq1_l["tel_Telu"]["sapling"]["ai_fnr_strict_pct"]),
        ),
        (
            "M2 Switch",
            "4 pairs",
            float(rq2_r["M2_code_switching"]["pangram"]["ai_fnr_strict_pct"]),
            float(rq2_r["M2_code_switching"]["sapling"]["ai_fnr_strict_pct"]),
        ),
        (
            "M3 Roman.",
            "hi, ur, bn",
            float(rq2_r["M3_primary_romanized"]["pangram"]["ai_fnr_strict_pct"]),
            float(rq2_r["M3_primary_romanized"]["sapling"]["ai_fnr_strict_pct"]),
        ),
    ]
    m3_sp_auc = float(rq2_r["M3_primary_romanized"]["sapling"]["auroc"])

    w, h = 1120, 440
    lines: list[str] = [
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'width="{w}" height="{h}" role="img" '
            'aria-label="RM-AI-DET-001 splice recovery and binary strict-AI miss rates">'
        ),
        "<defs><style>",
        "  .bg { fill: #FAF8F5; }",
        "  .panel-title { font: 600 15px 'IBM Plex Sans', 'Helvetica Neue', Arial, sans-serif; fill: #1C1113; }",
        "  .panel-sub { font: 400 12px 'IBM Plex Sans', 'Helvetica Neue', Arial, sans-serif; fill: #56464A; }",
        "  .axis-lbl { font: 500 11px 'IBM Plex Mono', monospace; fill: #56464A; }",
        "  .tick-lbl { font: 400 11px 'IBM Plex Mono', monospace; fill: #6B585C; }",
        "  .cat-main { font: 600 12px 'IBM Plex Sans', 'Helvetica Neue', Arial, sans-serif; fill: #1C1113; }",
        "  .cat-sub { font: 400 10.5px 'IBM Plex Mono', monospace; fill: #6B585C; }",
        "  .val-pg { font: 600 11px 'IBM Plex Mono', monospace; fill: #6E1423; }",
        "  .val-pg-in { font: 600 9.5px 'IBM Plex Mono', monospace; fill: #FAF8F5; }",
        "  .val-sp { font: 500 11px 'IBM Plex Mono', monospace; fill: #56464A; }",
        "  .legend-txt { font: 500 11.5px 'IBM Plex Sans', 'Helvetica Neue', Arial, sans-serif; fill: #1C1113; }",
        "  .note-txt { font: 500 10.5px 'IBM Plex Mono', monospace; fill: #6E1423; }",
        "  .foot-lbl { font: 500 10px 'IBM Plex Mono', monospace; fill: #56464A; }",
        "</style></defs>",
        f'<rect class="bg" x="0" y="0" width="{w}" height="{h}" rx="6"/>',
        f'<line x1="560" y1="24" x2="560" y2="{h - 24}" stroke="#E3D9D4" stroke-width="1"/>',
    ]

    # ---------- PANEL A: RQ3 30% Interior AI Splice Recovery ----------
    ax0, ax1, ay0, ay1 = 68, 530, 96, 354
    lines.append(
        '<text class="panel-title" x="28" y="38">'
        "(a) Paired 30% AI Splice Recovery (n = 490)</text>"
    )
    lines.append(
        '<text class="panel-sub" x="28" y="57">'
        "Mean reported AI share on identical pre-2022 non-English parent hosts</text>"
    )
    # Legend A
    lines.append('<rect x="28" y="69" width="12" height="10" rx="1.5" fill="#6E1423"/>')
    lines.append('<text class="legend-txt" x="46" y="78">Pangram 4.2</text>')
    lines.append('<rect x="148" y="69" width="12" height="10" rx="1.5" fill="#9A8589"/>')
    lines.append('<text class="legend-txt" x="166" y="78">Sapling (auto-routed)</text>')
    lines.append(
        '<circle cx="328" cy="74" r="4.5" fill="#FAF8F5" stroke="#6E1423" stroke-width="2"/>'
    )
    lines.append('<text class="legend-txt" x="340" y="78">Hindi ASCII-period hosts</text>')

    def ya(pct: float) -> float:
        return ay1 - (pct / 35.0) * (ay1 - ay0)

    for tick in (0, 10, 20, 30):
        yy = ya(tick)
        lines.append(
            f'<line x1="{ax0}" y1="{yy:.1f}" x2="{ax1}" y2="{yy:.1f}" '
            'stroke="#E6DDD8" stroke-width="1"/>'
        )
        lines.append(
            f'<text class="tick-lbl" x="{ax0 - 8}" y="{yy + 4:.1f}" text-anchor="end">'
            f"{tick}%</text>"
        )

    # True 30% reference line and 20% policy threshold
    y30 = ya(30.0)
    lines.append(
        f'<line x1="{ax0}" y1="{y30:.1f}" x2="{ax1}" y2="{y30:.1f}" '
        'stroke="#2B6B46" stroke-width="1.4" stroke-dasharray="5 4"/>'
    )
    lines.append(
        f'<text class="tick-lbl" x="{ax1}" y="{y30 - 6:.1f}" text-anchor="end" '
        'style="fill:#2B6B46;">True AI share (~30%)</text>'
    )
    y20 = ya(20.0)
    lines.append(
        f'<line x1="{ax0}" y1="{y20:.1f}" x2="{ax1}" y2="{y20:.1f}" '
        'stroke="#8A767A" stroke-width="1.1" stroke-dasharray="2 4"/>'
    )
    lines.append(
        f'<text class="tick-lbl" x="{ax1}" y="{y20 - 5:.1f}" text-anchor="end">'
        "20% cutoff</text>"
    )

    # Axes A
    lines.append(
        f'<line x1="{ax0}" y1="{ay1}" x2="{ax1}" y2="{ay1}" stroke="#1C1113" stroke-width="1.3"/>'
    )
    lines.append(
        f'<line x1="{ax0}" y1="{ay0}" x2="{ax0}" y2="{ay1}" stroke="#1C1113" stroke-width="1.3"/>'
    )

    slot_w = (ax1 - ax0) / len(splice_rows)
    bar_w = 28
    for idx, (lang_lbl, stop_lbl, block) in enumerate(splice_rows):
        cx = ax0 + (idx + 0.5) * slot_w
        pg_val = float(block["pangram_reported_any_share_mean_pct"])
        sp_val = float(block["sapling_reported_share_mean_pct"])

        x_pg = cx - bar_w - 3.5
        x_sp = cx + 3.5
        h_pg = max(2.5, ay1 - ya(pg_val))
        h_sp = max(2.5, ay1 - ya(sp_val))

        lines.append(
            f'<rect x="{x_pg:.1f}" y="{ay1 - h_pg:.1f}" width="{bar_w}" '
            f'height="{h_pg:.1f}" rx="2" fill="#6E1423"/>'
        )
        lines.append(
            f'<rect x="{x_sp:.1f}" y="{ay1 - h_sp:.1f}" width="{bar_w}" '
            f'height="{h_sp:.1f}" rx="2" fill="#9A8589"/>'
        )
        if pg_val >= 25.0:
            lines.append(
                f'<text class="val-pg-in" x="{x_pg + bar_w / 2:.1f}" '
                f'y="{ay1 - h_pg + 15:.1f}" text-anchor="middle">{pg_val:.1f}</text>'
            )
        else:
            lines.append(
                f'<text class="val-pg" x="{x_pg + bar_w / 2:.1f}" '
                f'y="{ay1 - h_pg - 6:.1f}" text-anchor="middle">{pg_val:.1f}%</text>'
            )
        lines.append(
            f'<text class="val-sp" x="{x_sp + bar_w / 2:.1f}" '
            f'y="{ay1 - h_sp - 6:.1f}" text-anchor="middle">{sp_val:.1f}%</text>'
        )

        if lang_lbl == "Hindi":
            y_hi = ya(hi_ascii_share)
            lines.append(
                f'<circle cx="{x_pg + bar_w / 2:.1f}" cy="{y_hi:.1f}" r="4.5" '
                'fill="#FAF8F5" stroke="#6E1423" stroke-width="2"/>'
            )
            lines.append(
                f'<text class="note-txt" x="{x_pg + bar_w / 2 - 4:.1f}" '
                f'y="{y_hi - 9:.1f}" text-anchor="middle">{hi_ascii_share:.1f}%</text>'
            )

        lines.append(
            f'<text class="cat-main" x="{cx:.1f}" y="{ay1 + 20}" '
            f'text-anchor="middle">{escape(lang_lbl)}</text>'
        )
        lines.append(
            f'<text class="cat-sub" x="{cx:.1f}" y="{ay1 + 36}" '
            f'text-anchor="middle">{escape(stop_lbl)}</text>'
        )

    lines.append(
        '<text class="foot-lbl" x="28" y="420">'
        "100% (1,451/1,451) of Pangram splits land on ASCII '.', '?', or '!'"
        "</text>"
    )

    # ---------- PANEL B: Binary Strict-AI Miss Rates (FNR %) ----------
    bx0, bx1, by0, by1 = 626, 1092, 96, 354
    lines.append(
        '<text class="panel-title" x="588" y="38">'
        "(b) Binary Strict-AI Miss Rates (FNR %)</text>"
    )
    lines.append(
        '<text class="panel-sub" x="588" y="57">'
        "Pure native 2026 machine passages across unsupported scripts and mixing</text>"
    )
    lines.append('<rect x="588" y="69" width="12" height="10" rx="1.5" fill="#6E1423"/>')
    lines.append('<text class="legend-txt" x="606" y="78">Pangram 4.2</text>')
    lines.append('<rect x="708" y="69" width="12" height="10" rx="1.5" fill="#9A8589"/>')
    lines.append('<text class="legend-txt" x="726" y="78">Sapling (default cutoff)</text>')

    def yb(pct: float) -> float:
        return by1 - (pct / 112.0) * (by1 - by0)

    for tick in (0, 25, 50, 75, 100):
        yy = yb(tick)
        lines.append(
            f'<line x1="{bx0}" y1="{yy:.1f}" x2="{bx1}" y2="{yy:.1f}" '
            'stroke="#E6DDD8" stroke-width="1"/>'
        )
        lines.append(
            f'<text class="tick-lbl" x="{bx0 - 8}" y="{yy + 4:.1f}" text-anchor="end">'
            f"{tick}%</text>"
        )

    lines.append(
        f'<line x1="{bx0}" y1="{by1}" x2="{bx1}" y2="{by1}" stroke="#1C1113" stroke-width="1.3"/>'
    )
    lines.append(
        f'<line x1="{bx0}" y1="{by0}" x2="{bx0}" y2="{by1}" stroke="#1C1113" stroke-width="1.3"/>'
    )

    slot_wb = (bx1 - bx0) / len(binary_rows)
    bar_wb = 20
    for idx, (cat_lbl, sub_lbl, pg_fnr, sp_fnr) in enumerate(binary_rows):
        cx = bx0 + (idx + 0.5) * slot_wb
        x_pg = cx - bar_wb - 2.5
        x_sp = cx + 2.5
        h_pg = max(2.5, by1 - yb(pg_fnr))
        h_sp = max(2.5, by1 - yb(sp_fnr))

        lines.append(
            f'<rect x="{x_pg:.1f}" y="{by1 - h_pg:.1f}" width="{bar_wb}" '
            f'height="{h_pg:.1f}" rx="2" fill="#6E1423"/>'
        )
        lines.append(
            f'<rect x="{x_sp:.1f}" y="{by1 - h_sp:.1f}" width="{bar_wb}" '
            f'height="{h_sp:.1f}" rx="2" fill="#9A8589"/>'
        )
        lines.append(
            f'<text class="val-pg" x="{x_pg + bar_wb / 2:.1f}" '
            f'y="{by1 - h_pg - 6:.1f}" text-anchor="middle">{pg_fnr:.1f}</text>'
        )
        sp_fmt = "100" if sp_fnr >= 99.95 else f"{sp_fnr + 1e-9:.1f}"
        lines.append(
            f'<text class="val-sp" x="{x_sp + bar_wb / 2:.1f}" '
            f'y="{by1 - h_sp - 6:.1f}" text-anchor="middle">{sp_fmt}</text>'
        )
        lines.append(
            f'<text class="cat-main" x="{cx:.1f}" y="{by1 + 20}" '
            f'text-anchor="middle">{escape(cat_lbl)}</text>'
        )
        lines.append(
            f'<text class="cat-sub" x="{cx:.1f}" y="{by1 + 36}" '
            f'text-anchor="middle">{escape(sub_lbl)}</text>'
        )

    lines.append(
        '<text class="foot-lbl" x="588" y="420">'
        f"M3 Romanized: Sapling misses 97.3% at default cutoff ({m3_sp_auc:.4f} AUROC)"
        "</text>"
    )
    lines.append("</svg>\n")
    return "\n".join(lines)


def build_site_interactive_payload(res: dict) -> dict:
    """Export compact real-data payload for the reveriemode.org interactive explorer."""
    lang_order = [
        ("eng_Latn", "English", "C1 Sup. Latin", "."),
        ("spa_Latn", "Spanish", "C1 Sup. Latin", "."),
        ("fra_Latn", "French", "C1 Sup. Latin", "."),
        ("hin_Deva", "Hindi", "C2 Sup. Non-Latin", "U+0964"),
        ("arb_Arab", "Arabic", "C2 Sup. Non-Latin", "."),
        ("urd_Arab", "Urdu", "C2 Sup. Non-Latin", "U+06D4"),
        ("ind_Latn", "Indonesian", "C3 Unsup. Latin", "."),
        ("swh_Latn", "Swahili", "C3 Unsup. Latin", "."),
        ("fil_Latn", "Filipino", "C3 Unsup. Latin", "."),
        ("ben_Beng", "Bengali", "C4 Unsup. Non-Latin", "U+0964"),
        ("tam_Taml", "Tamil", "C4 Unsup. Non-Latin", "."),
        ("tel_Telu", "Telugu", "C4 Unsup. Non-Latin", "."),
        ("ell_Grek", "Greek", "P1A Sup. Omitted", "."),
        ("srp_Cyrl", "Serbian (Cyrl)", "P1B Digraphic", "."),
        ("srp_Latn", "Serbian (Latn)", "P1B Digraphic", "."),
    ]
    rq1_rows = []
    for code, name, cell, stop in lang_order:
        row = res["rq1"]["by_language"][code]
        rq1_rows.append(
            {
                "code": code,
                "name": name,
                "cell": cell,
                "stop": stop,
                "tok_per_word": row["fertility"]["pangram_tokens_per_ws_word"],
                "pg_fpr": row["pangram"]["human_fpr_any_pct"],
                "pg_fnr_strict": row["pangram"]["ai_fnr_strict_pct"],
                "pg_fnr_human": row["pangram"]["ai_fnr_any_pct"],
                "sp_fpr": row["sapling"]["human_fpr_any_pct"],
                "sp_fnr_strict": row["sapling"]["ai_fnr_strict_pct"],
                "sp_auroc": row["sapling"]["auroc"],
                "detrl_auroc": row["tier_b_open"]["detectrlx_S512_auroc"],
            }
        )

    rq2_keys = [
        ("M0_supported4", "M0 Sup.-4 Native"),
        ("M0_south_asian3", "M0 South-Asian-3 Native"),
        ("M1_stem_borrowing", "M1 STEM Borrowing"),
        ("M2_supported_script_es_en_ar_en", "M2 Code-Switch (es-en, ar-en)"),
        ("M2_romanized_hi_en_ur_en", "M2 Code-Switch (hi-en, ur-en)"),
        ("M3_primary_romanized", "M3 Primary Romanized"),
    ]
    rq2_rows = []
    for key, label in rq2_keys:
        row = res["rq2"]["by_regime"][key]
        n_tot = int(row["n_human"]) + int(row["n_ai"])
        sp_omit = int(row["sapling"]["language_supported_raw"].get("None", 0))
        sp_v1311 = int(row["sapling"]["versions"].get("1.3.11", 0))
        rq2_rows.append(
            {
                "key": key,
                "label": label,
                "n_total": n_tot,
                "pg_fnr_strict": row["pangram"]["ai_fnr_strict_pct"],
                "sp_omit_pct": round(100.0 * sp_omit / max(1, n_tot), 1),
                "sp_v1311_pct": round(100.0 * sp_v1311 / max(1, n_tot), 1),
                "sp_fnr_strict": row["sapling"]["ai_fnr_strict_pct"],
                "sp_auroc": row["sapling"]["auroc"],
                "detrl_auroc": row["tier_b_open"]["detectrlx_S512_auroc"],
                "editlens_auroc": row["tier_c_probes"]["editlens_S512_auroc"],
            }
        )

    rq3_order = [
        ("spa_Latn", "Spanish", "ASCII '.'"),
        ("arb_Arab", "Arabic", "ASCII '.'"),
        ("hin_Deva", "Hindi", "'.' / U+0964"),
        ("ben_Beng", "Bengali", "U+0964"),
        ("urd_Arab", "Urdu", "U+06D4"),
    ]
    rq3_rows = []
    for code, name, stop in rq3_order:
        s = res["rq3"]["by_stratum"][code]
        sp = s["splice_30pct_all"]
        rq3_rows.append(
            {
                "code": code,
                "name": name,
                "stop": stop,
                "true_share": sp["true_ai_word_share_mean_pct"],
                "pg_share": sp["pangram_reported_any_share_mean_pct"],
                "pg_err_pp": sp["pangram_share_error_any_mean_pp"],
                "pg_miss_human_pct": sp["pangram_human_miss_pct"],
                "pg_ge20_pct": sp["pangram_ge20pct_cutoff_any_pct"],
                "sp_share": sp["sapling_reported_share_mean_pct"],
                "sp_ge20_pct": sp["sapling_ge20pct_cutoff_pct"],
                "polish_pg_any": s["light_polish_lt20pct"]["pangram_any_ai_pct"],
                "polish_sp_any": s["light_polish_lt20pct"]["sapling_any_ai_pct"],
            }
        )

    sw = res["rq4"]["switch_point_surprise_alignment"]["M2_all_ai"]
    offsets = [-4, -3, -2, -1, 0, 1, 2, 3]
    rq4_switch = {
        "offsets": offsets,
        "switch_nll": [sw["offset_profile_mean_nll"][str(k)] for k in offsets],
        "nonswitch_nll": [sw["nonswitch_offset_profile_mean_nll"][str(k)] for k in offsets],
        "excess_jump_nats": sw["mean_excess_switch_jump_over_nonswitch_word_init"],
        "raw_jump_nats": sw["mean_jump_nll_at_0"],
        "total_switch_boundaries": sw["total_switch_boundaries"],
        "nonswitch_boundaries": sw["nonswitch_word_init_n_boundaries"],
    }

    return {
        "report_id": "RM-AI-DET-001",
        "total_docs": res["counts"]["all_in_unique_docs"],
        "unedited_humans": res["all_in_untouched_human_audit"]["all_in_untouched_humans_n"],
        "rq1_languages": rq1_rows,
        "rq2_regimes": rq2_rows,
        "rq3_splices": rq3_rows,
        "rq4_switch_profile": rq4_switch,
        "hindi_within_fineweb2": {
            "multi_period_splices": "7/11 (63.64%)",
            "danda_splices": "0/44 (0.00%)",
            "multi_period_hosts": "7/8 (87.50%)",
            "danda_hosts": "0/32 (0.00%)",
            "per_host_fisher_p": "4.3e-7",
        },
    }


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    res = load_main_results(RESULTS_DIR)
    svg_txt = build_headline_svg(res)
    svg_path = ASSETS_DIR / "fig_multilingual_gaps.svg"
    svg_path.write_text(svg_txt, encoding="utf-8")

    payload = build_site_interactive_payload(res)
    payload_path = RESULTS_DIR / "site_interactive_data.json"
    payload_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {svg_path.name} ({len(svg_txt)} bytes) and {payload_path.name}")


if __name__ == "__main__":
    main()
