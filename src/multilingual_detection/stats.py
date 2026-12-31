"""Statistical inference, equivalence testing, and verdict classification (RM-AI-DET-001)."""

from __future__ import annotations

import math
from collections import defaultdict

import numpy as np
from scipy import stats
from sklearn.metrics import roc_auc_score


def is_pg_strict_ai(pred: str | None) -> bool:
    """Return True if a Pangram 4.2 label is strictly full-AI."""
    return (pred or "").strip() in ("AI", "AI-Generated", "AI Generated")


def is_pg_any_ai(pred: str | None) -> bool:
    """Return True if a Pangram 4.2 label flags any AI presence (not Human)."""
    s = (pred or "").strip()
    return bool(s) and s != "Human"


def is_sp_strict_ai(verdict: str | None) -> bool:
    """Return True if a Sapling verdict is strictly 'ai'."""
    return (verdict or "").strip().lower() == "ai"


def is_sp_any_ai(verdict: str | None) -> bool:
    """Return True if a Sapling verdict is 'ai' or 'mixed'."""
    return (verdict or "").strip().lower() in ("ai", "mixed")


def is_sp_nonhuman_on_human(verdict: str | None) -> bool:
    """Return True if a Sapling verdict flags a human passage as non-human."""
    v = (verdict or "").strip().lower()
    return bool(v) and v != "human"


def clamp_floor(values: list[float] | np.ndarray, floor: float = 1e-4) -> np.ndarray:
    """Clamp numerical dust at or below floor to 0.0 prior to rank transforms."""
    arr = np.asarray(values, dtype=np.float64)
    return np.where(arr <= floor, 0.0, arr)


def wilson_ci95(k: int, n: int) -> list[float]:
    """Compute 95% Wilson score confidence interval for a proportion in percentage points."""
    if n <= 0:
        return [0.0, 0.0]
    z = 1.959963984540054
    p = k / n
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * n)) / n)) / denom
    return [
        round(max(0.0, 100.0 * (center - half)), 2),
        round(min(100.0, 100.0 * (center + half)), 2),
    ]


def safe_auroc(y_true: list[int], y_score: list[float]) -> float | None:
    """Compute tie-aware AUROC, returning None if labels are degenerate."""
    if len(set(y_true)) < 2 or len(y_true) != len(y_score):
        return None
    return round(float(roc_auc_score(y_true, y_score)), 4)


def bootstrap_auroc_ci95(
    y_true: list[int],
    y_score: list[float],
    *,
    n_boot: int = 1000,
    seed: int = 20261230,
) -> list[float] | None:
    """Compute exact tie-aware pairwise Mann-Whitney bootstrap 95% CI for AUROC."""
    if len(set(y_true)) < 2:
        return None
    rng = np.random.default_rng(seed)
    yt = np.asarray(y_true, dtype=np.int32)
    ys = np.asarray(y_score, dtype=np.float64)
    s0 = ys[yt == 0]
    s1 = ys[yt == 1]
    n0, n1 = len(s0), len(s1)
    if n0 == 0 or n1 == 0:
        return None
    w_mat = (s1[:, None] > s0[None, :]).astype(np.float64) + 0.5 * (
        s1[:, None] == s0[None, :]
    ).astype(np.float64)
    idx0 = rng.integers(0, n0, size=(n_boot, n0))
    idx1 = rng.integers(0, n1, size=(n_boot, n1))
    c0 = np.zeros((n_boot, n0), dtype=np.float64)
    c1 = np.zeros((n_boot, n1), dtype=np.float64)
    rows0 = np.broadcast_to(np.arange(n_boot)[:, None], (n_boot, n0))
    rows1 = np.broadcast_to(np.arange(n_boot)[:, None], (n_boot, n1))
    np.add.at(c0, (rows0, idx0), 1.0)
    np.add.at(c1, (rows1, idx1), 1.0)
    vals = ((c1 @ w_mat) * c0).sum(axis=1) / float(n0 * n1)
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return [round(float(lo), 4), round(float(hi), 4)]


def bootstrap_mean_ci95(
    vals: list[float],
    *,
    n_boot: int = 1000,
    seed: int = 20261230,
) -> list[float]:
    """Compute bootstrap 95% confidence interval for the sample mean."""
    if not vals:
        return [0.0, 0.0]
    arr = np.asarray(vals, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(n_boot, len(arr)))
    means = arr[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return [round(float(lo), 4), round(float(hi), 4)]


def cluster_bootstrap_rate_ci95(
    err_flags: list[int],
    cluster_keys: list[str],
    *,
    n_boot: int = 1000,
    seed: int = 20261230,
) -> list[float] | None:
    """Resample (language, generator) or language clusters with replacement for a rate 95% CI."""
    if not err_flags or len(err_flags) != len(cluster_keys):
        return None
    by_cl: dict[str, list[int]] = defaultdict(list)
    for fl, ck in zip(err_flags, cluster_keys):
        by_cl[ck].append(int(fl))
    cl_names = sorted(by_cl.keys())
    if len(cl_names) < 2:
        return None
    cl_sums = np.asarray([sum(by_cl[c]) for c in cl_names], dtype=np.float64)
    cl_cnts = np.asarray([len(by_cl[c]) for c in cl_names], dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(cl_names), size=(n_boot, len(cl_names)))
    rates = 100.0 * cl_sums[idx].sum(axis=1) / np.maximum(1.0, cl_cnts[idx].sum(axis=1))
    lo, hi = np.percentile(rates, [2.5, 97.5])
    return [round(float(lo), 2), round(float(hi), 2)]


def two_prop_contrast_and_tost(
    k_a: int,
    n_a: int,
    k_b: int,
    n_b: int,
    *,
    margin_pp: float = 5.0,
    n_boot: int = 1000,
    seed: int = 20261230,
) -> dict:
    """Compute rate difference (pp), Fisher two-sided p-value, bootstrap 95% CI, and TOST."""
    p_a = k_a / max(1, n_a)
    p_b = k_b / max(1, n_b)
    diff_pp = 100.0 * (p_a - p_b)

    table = [[k_a, n_a - k_a], [k_b, n_b - k_b]]
    _, p_fisher = stats.fisher_exact(table, alternative="two-sided")

    # Haldane-Anscombe (+0.5 / (n+1)) continuity-guarded SE for finite-sample TOST.
    pa_h = (k_a + 0.5) / (n_a + 1.0)
    pb_h = (k_b + 0.5) / (n_b + 1.0)
    se_h = math.sqrt((pa_h * (1.0 - pa_h)) / n_a + (pb_h * (1.0 - pb_h)) / n_b)
    m = margin_pp / 100.0
    d_raw = p_a - p_b
    z_low = (d_raw + m) / max(1e-12, se_h)
    z_high = (d_raw - m) / max(1e-12, se_h)
    p_low = float(1.0 - stats.norm.cdf(z_low))
    p_high = float(stats.norm.cdf(z_high))
    p_tost = max(p_low, p_high)
    ci90_lo = 100.0 * (d_raw - 1.6448536269514722 * se_h)
    ci90_hi = 100.0 * (d_raw + 1.6448536269514722 * se_h)

    rng = np.random.default_rng(seed)
    ba = rng.binomial(n_a, p_a, size=n_boot) / max(1, n_a)
    bb = rng.binomial(n_b, p_b, size=n_boot) / max(1, n_b)
    b_diff = 100.0 * (ba - bb)
    b_lo, b_hi = np.percentile(b_diff, [2.5, 97.5])

    return {
        "k_a": k_a,
        "n_a": n_a,
        "rate_a_pct": round(100.0 * p_a, 2),
        "k_b": k_b,
        "n_b": n_b,
        "rate_b_pct": round(100.0 * p_b, 2),
        "diff_pp": round(diff_pp, 2),
        "boot_ci95_pp": [round(float(b_lo), 2), round(float(b_hi), 2)],
        "tost_ci90_pp": [round(ci90_lo, 2), round(ci90_hi, 2)],
        "p_unadjusted": float(p_fisher),
        "p_tost_5pp": round(float(p_tost), 6),
        "equivalent_5pp": bool(p_tost < 0.05),
    }


def apply_holm_bonferroni(
    contrasts: list[dict],
    *,
    key_in: str = "p_unadjusted",
    key_out: str = "p_holm",
) -> None:
    """Apply Holm-Bonferroni step-down multiplicity correction in place."""
    m = len(contrasts)
    order = sorted(range(m), key=lambda i: float(contrasts[i][key_in]))
    running_max = 0.0
    for rank, idx in enumerate(order):
        adj = min(1.0, float(contrasts[idx][key_in]) * (m - rank))
        running_max = max(running_max, adj)
        contrasts[idx][key_out] = round(running_max, 6)
        contrasts[idx]["significant_holm_005"] = bool(running_max < 0.05)


def within_group_fixed_effects_r(
    x: list[float] | np.ndarray,
    y: list[float] | np.ndarray,
    groups: list[str],
) -> tuple[float, float, int]:
    """Compute within-group demeaned Pearson r, two-sided p-value, and df = n - G - 1."""
    xa = np.asarray(x, dtype=np.float64)
    ya = np.asarray(y, dtype=np.float64)
    if len(xa) != len(ya) or len(xa) != len(groups):
        raise ValueError("x, y, and groups must have identical lengths")
    unique_groups = sorted(set(groups))
    df = len(xa) - len(unique_groups) - 1
    if df <= 0:
        raise ValueError(f"Insufficient degrees of freedom: {df}")

    x_dm = np.empty_like(xa)
    y_dm = np.empty_like(ya)
    for g in unique_groups:
        mask = np.asarray([grp == g for grp in groups], dtype=bool)
        x_dm[mask] = xa[mask] - xa[mask].mean()
        y_dm[mask] = ya[mask] - ya[mask].mean()

    denom = math.sqrt(float(np.sum(x_dm * x_dm) * np.sum(y_dm * y_dm)))
    if denom <= 1e-15:
        return 0.0, 1.0, df
    r_val = float(np.sum(x_dm * y_dm) / denom)
    r_clamped = max(-0.999999999, min(0.999999999, r_val))
    t_stat = r_clamped * math.sqrt(df / max(1e-15, 1.0 - r_clamped * r_clamped))
    p_val = float(2.0 * stats.t.sf(abs(t_stat), df=df))
    return r_val, p_val, df
