#!/usr/bin/env python3
"""Fast local sanity verification of multilingual hygiene, statistics, and locked results."""

from __future__ import annotations

import pathlib

import numpy as np

from multilingual_detection.hygiene import (
    compute_cmi,
    lint_document,
    normalize_nfc,
    pangram_credits,
    split_sentences_multilingual,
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
    clamp_floor,
    safe_auroc,
    two_prop_contrast_and_tost,
    wilson_ci95,
    within_group_fixed_effects_r,
)

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
RESULTS_DIR = REPO_ROOT / "results"


def main() -> None:
    # 1. Effective words per window (Eq. 1)
    assert abs(effective_words_per_window(512, 3.744) - 136.7521) < 1e-3
    assert is_ascii_sentence_stop(".")
    assert not is_ascii_sentence_stop("\u0964")
    assert is_non_ascii_south_asian_stop("\u0964")
    assert is_non_ascii_south_asian_stop("\u06d4")

    # 2. Multilingual sentence splitting with Devanagari danda and Urdu full stop
    hi_text = (
        "\u092f\u0939 \u090f\u0915 \u0938\u093e\u0927\u093e\u0930\u0923 \u0935\u093e\u0915\u094d\u092f \u0939\u0948\u0964 "
        "\u0926\u0942\u0938\u0930\u093e \u0935\u093e\u0915\u094d\u092f \u092d\u0940 \u092a\u0942\u0930\u094d\u0923 \u0939\u0948\u0964"
    )
    assert len(split_sentences_multilingual(hi_text)) == 2
    ur_text = (
        "\u06cc\u06c1 \u0627\u06cc\u06a9 \u0633\u0627\u062f\u06c1 \u062c\u0645\u0644\u06c1 \u06c1\u06d2\u06d4 "
        "\u062f\u0648\u0633\u0631\u0627 \u062c\u0645\u0644\u06c1 \u0628\u06be\u06cc \u0645\u06a9\u0645\u0644 \u06c1\u06d2\u06d4"
    )
    assert len(split_sentences_multilingual(ur_text)) == 2

    # 3. CMI and prose hygiene linter
    base_sents = [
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
    raw_words = normalize_nfc(" ".join(base_sents * 3)).split()
    sample = " ".join(raw_words[:250]) + " Yeh badlav har community ke liye important hai."
    lint_res = lint_document(sample, slice_id="Hinglish")
    assert lint_res.ok, f"Expected clean Hinglish sample: {lint_res.reasons}"
    assert pangram_credits(sample) == 3
    cmi_out = compute_cmi(sample, "Hinglish")
    assert cmi_out["cmi"] >= 0.20

    # 4. Statistical tests: TOST equivalence, Holm-Bonferroni, floor clamp, FE regression
    c_eq = two_prop_contrast_and_tost(0, 360, 0, 360, margin_pp=5.0)
    assert c_eq["equivalent_5pp"] and c_eq["p_tost_5pp"] < 0.0001
    c_diff = two_prop_contrast_and_tost(80, 360, 0, 360, margin_pp=5.0)
    assert not c_diff["equivalent_5pp"] and abs(c_diff["diff_pp"] - 22.22) < 0.01
    contrasts = [c_eq, c_diff]
    apply_holm_bonferroni(contrasts)
    assert contrasts[1]["significant_holm_005"]
    assert wilson_ci95(0, 2220)[1] == 0.17

    clamped = clamp_floor([1e-12, 1e-5, 0.25, 0.99], floor=1e-4)
    assert clamped[0] == 0.0 and clamped[1] == 0.0 and clamped[2] == 0.25
    assert safe_auroc([0, 0, 1, 1], [0.1, 0.2, 0.8, 0.9]) == 1.0

    # Synthetic Simpson-like group shift: pooled r high, within-group FE r == 0
    x_fe = np.array([1.0, 2.0, 3.0, 10.0, 11.0, 12.0])
    y_fe = np.array([0.0, 0.0, 0.0, 30.0, 30.0, 30.0])
    r_fe, p_fe, df_fe = within_group_fixed_effects_r(x_fe, y_fe, ["A", "A", "A", "B", "B", "B"])
    assert abs(r_fe) < 1e-9 and p_fe == 1.0 and df_fe == 3

    # 5. Locked aggregate result artifacts
    main_res = load_main_results(RESULTS_DIR)
    kt_res = load_kill_test_report(RESULTS_DIR)
    ctrl_rows = load_word_initial_controls(RESULTS_DIR)
    assert main_res["counts"]["main_unique_docs"] == 5870
    assert main_res["counts"]["all_in_unique_docs"] == 6110
    assert kt_res["decision"]["verdict"] == "GO"
    assert len(ctrl_rows) == 520
    assert all("text" not in r for r in ctrl_rows)

    print(
        "SANITY PASS: hygiene, CMI, TOST/Holm, FE regression, and locked results "
        f"(6,110 docs, {len(ctrl_rows)} word-initial control rows) verified."
    )


if __name__ == "__main__":
    main()
