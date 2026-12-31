"""Core mathematical, prose-hygiene, and locked-artifact tests for RM-AI-DET-001."""

from __future__ import annotations

import pathlib

import numpy as np
import pytest

from multilingual_detection.hygiene import (
    check_batch_domain_caps,
    check_script_ratio,
    compute_cmi,
    extract_registered_host,
    lint_document,
    normalize_nfc,
    pangram_credits,
    split_sentences_multilingual,
    validate_romanized_south_asian,
)
from multilingual_detection.schemas import (
    effective_words_per_window,
    is_ascii_sentence_stop,
    is_non_ascii_south_asian_stop,
    load_kill_test_report,
    load_main_results,
    load_word_initial_controls,
)
from multilingual_detection.stats import (
    apply_holm_bonferroni,
    bootstrap_auroc_ci95,
    clamp_floor,
    cluster_bootstrap_rate_ci95,
    is_pg_any_ai,
    is_pg_strict_ai,
    is_sp_any_ai,
    is_sp_strict_ai,
    safe_auroc,
    two_prop_contrast_and_tost,
    wilson_ci95,
    within_group_fixed_effects_r,
)

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
RESULTS_DIR = REPO_ROOT / "results"


def test_effective_words_and_sentence_stops() -> None:
    assert abs(effective_words_per_window(512, 1.344) - 380.9524) < 1e-3
    assert abs(effective_words_per_window(512, 3.355) - 152.608) < 1e-2
    with pytest.raises(ValueError):
        effective_words_per_window(512, 0.0)

    assert is_ascii_sentence_stop(".")
    assert is_ascii_sentence_stop("?")
    assert is_ascii_sentence_stop("!")
    assert not is_ascii_sentence_stop("\u0964")
    assert not is_ascii_sentence_stop("\u06d4")
    assert is_non_ascii_south_asian_stop("\u0964")
    assert is_non_ascii_south_asian_stop("\u0965")
    assert is_non_ascii_south_asian_stop("\u06d4")


def test_multilingual_sentence_splitter_and_credits() -> None:
    hindi = (
        "\u092f\u0939 \u092a\u0939\u0932\u093e \u0938\u092e\u093e\u091a\u093e\u0930 \u0935\u093e\u0915\u094d\u092f \u0939\u0948\u0964 "
        "\u092f\u0939 \u0926\u0942\u0938\u0930\u093e \u0935\u093e\u0915\u094d\u092f \u0939\u0948\u0964 "
        "\u092f\u0939 \u0924\u0940\u0938\u0930\u093e \u0935\u093e\u0915\u094d\u092f \u0939\u0948\u0964"
    )
    assert len(split_sentences_multilingual(hindi)) == 3
    ratio, _ = check_script_ratio(hindi, "DEVANAGARI")
    assert ratio == 1.0

    urdu = (
        "\u06cc\u06c1 \u067e\u06c1\u0644\u0627 \u0645\u06a9\u0645\u0644 \u062c\u0645\u0644\u06c1 \u06c1\u06d2\u06d4 "
        "\u06cc\u06c1 \u062f\u0648\u0633\u0631\u0627 \u0645\u06a9\u0645\u0644 \u062c\u0645\u0644\u06c1 \u06c1\u06d2\u06d4"
    )
    assert len(split_sentences_multilingual(urdu)) == 2

    assert pangram_credits("word " * 240) == 3
    assert pangram_credits("word " * 285) == 3
    assert pangram_credits("word " * 320) == 4
    assert pangram_credits("word " * 385) == 4


def test_cmi_and_romanized_filters() -> None:
    hinglish_sents = [
        (
            "Aaj kal small towns mein digital payments ka adoption bahut fast grow kar raha hai "
            "because local shopkeepers instant mobile transfers prefer karte hain."
        ),
        (
            "Jab customers market jaate hain toh unhe cash carry karne ki zaroorat nahi hoti "
            "and every transaction becomes completely transparent for their monthly budget."
        ),
        (
            "However rural areas mein network connectivity abhi bhi ek major challenge bani hui "
            "hai jiski wajah se several merchants evening ke peak hours mein payment failures "
            "face karte hain."
        ),
        (
            "Agar banking institutions aur telecom operators milkar reliable offline payment "
            "solutions develop karein toh financial inclusion ka impact poore desh mein aur "
            "zyada strong ho sakta hai."
        ),
    ]
    words = normalize_nfc(" ".join(hinglish_sents * 3)).split()
    passage = " ".join(words[:250]) + " Yeh badlav har community ke liye important hai."

    cmi = compute_cmi(passage, "Hinglish")
    assert cmi["cmi"] >= 0.25
    assert cmi["intra_sentential_switches"] >= 10

    lint_ok = lint_document(passage, slice_id="Hinglish")
    assert lint_ok.ok, lint_ok.reasons

    lint_bad_url = lint_document(passage + " See https://example.com/test now.", slice_id="Hinglish")
    assert not lint_bad_url.ok
    assert "contains_url_or_domain_path" in lint_bad_url.reasons

    roman_urdu = (
        "Yeh kahani hamare shehar aur logon ki rozmarra zindagi ke baare mein hai. "
        "Har saal naye log yahan kaam aur taaleem ke liye aate hain aur apna waqt behtar banate hain. "
        "Is waqt samaj mein bahut si tabdeeliyaan aa rahi hain lekin purani riwayat abhi bhi zinda hai."
    )
    ok_rom, reasons_rom, details = validate_romanized_south_asian(roman_urdu)
    assert ok_rom, reasons_rom
    assert details["hi_ur_anchor_rate"] >= 0.14
    assert details["en_strict_function_rate"] <= 0.045

    ok_macron, reasons_macron, _ = validate_romanized_south_asian(
        "Yah bh\u0101\u1e63\u0101 aur itih\u0101s ke b\u0101re mein ek chho\u1e6d\u012b s\u012b b\u0101t hai."
    )
    assert not ok_macron
    assert any("iso15919" in r for r in reasons_macron)


def test_domain_caps_and_host_normalization() -> None:
    assert extract_registered_host("https://www.Example.org/news/1") == "example.org"
    assert extract_registered_host("https://m.bbc.com/hindi/story") == "bbc.com"
    rows = [
        {"id": "1", "label": 0, "slice_id": "hin_Deva", "source_corpus": "fineweb2", "source_url": "https://a.org/1"},
        {"id": "2", "label": 0, "slice_id": "hin_Deva", "source_corpus": "fineweb2", "source_url": "https://www.a.org/2"},
        {"id": "3", "label": 0, "slice_id": "hin_Deva", "source_corpus": "fineweb2", "source_url": "https://a.org/3"},
        {"id": "4", "label": 0, "slice_id": "hin_Deva", "source_corpus": "fineweb2", "source_url": "https://a.org/4"},
    ]
    ok, errs, _ = check_batch_domain_caps(rows, max_per_web_host=3)
    assert not ok
    assert any("domain_cap_exceeded" in e for e in errs)


def test_statistical_equivalence_holm_and_fixed_effects() -> None:
    # Pangram C3 vs C1: 0/360 vs 0/360 -> equivalent within +/- 5 pp
    eq = two_prop_contrast_and_tost(0, 360, 0, 360, margin_pp=5.0)
    assert eq["diff_pp"] == 0.0
    assert eq["equivalent_5pp"] is True
    assert eq["p_tost_5pp"] < 0.0001

    # Pangram C4 vs C1: 80/360 vs 0/360 -> +22.22 pp, not equivalent
    diff = two_prop_contrast_and_tost(80, 360, 0, 360, margin_pp=5.0)
    assert diff["diff_pp"] == 22.22
    assert diff["equivalent_5pp"] is False

    # Wilson 95% upper bound for 0/2,220 unedited archival humans is 0.17%
    assert wilson_ci95(0, 2220) == [0.0, 0.17]

    family = [eq, diff]
    apply_holm_bonferroni(family)
    assert family[0]["p_holm"] == 1.0
    assert family[1]["significant_holm_005"] is True

    # Floor clamping prevents 1e-26 numerical dust from breaking ties
    clamped = clamp_floor([1.2e-26, 5e-5, 1e-4, 0.35], floor=1e-4)
    assert list(clamped) == [0.0, 0.0, 0.0, 0.35]

    # Exact tie-aware AUROC and bootstrap CI
    y = [0, 0, 0, 1, 1, 1]
    s = [0.1, 0.2, 0.2, 0.8, 0.9, 0.95]
    assert safe_auroc(y, s) == 1.0
    assert bootstrap_auroc_ci95(y, s, n_boot=200) == [1.0, 1.0]

    # Cluster bootstrap handles multi-cluster flags cleanly
    ci = cluster_bootstrap_rate_ci95([0, 0, 1, 1, 1, 0], ["a", "a", "b", "b", "c", "c"], n_boot=300)
    assert ci is not None and 0.0 <= ci[0] <= ci[1] <= 100.0

    # Within-group fixed-effects correlation removes purely between-group slope
    x = np.array([1.0, 2.0, 3.0, 4.0, 10.0, 11.0, 12.0, 13.0])
    yv = np.array([1.0, 1.0, 1.0, 1.0, 25.0, 25.0, 25.0, 25.0])
    r_fe, p_fe, df_fe = within_group_fixed_effects_r(x, yv, ["g1"] * 4 + ["g2"] * 4)
    assert r_fe == 0.0 and p_fe == 1.0 and df_fe == 5

    # Verdict helpers
    assert is_pg_strict_ai("AI") and is_pg_any_ai("Mixed") and not is_pg_any_ai("Human")
    assert is_sp_strict_ai("ai") and is_sp_any_ai("mixed") and not is_sp_any_ai("human")


def test_locked_results_integrity_and_no_raw_texts() -> None:
    main_res = load_main_results(RESULTS_DIR)
    kt_res = load_kill_test_report(RESULTS_DIR)
    ctrl = load_word_initial_controls(RESULTS_DIR)

    assert main_res["counts"]["all_in_unique_docs"] == 6110
    assert main_res["all_in_untouched_human_audit"]["all_in_pangram_fp_any"] == 0
    assert main_res["sentinel_stability"]["max_abs_fraction_ai_drift"] == 0.0
    assert main_res["rq1"]["by_language"]["tel_Telu"]["pangram"]["ai_fnr_strict_pct"] == 46.67
    assert main_res["rq2"]["by_regime"]["M3_primary_romanized"]["sapling"]["ai_fnr_strict_pct"] == 97.33
    assert main_res["rq3"]["by_stratum"]["urd_Arab"]["splice_30pct_all"]["pangram_human_miss_pct"] == 100.0
    assert kt_res["decision"]["verdict"] == "GO"
    assert len(ctrl) == 520
    for row in ctrl:
        assert "text" not in row and "passage" not in row
