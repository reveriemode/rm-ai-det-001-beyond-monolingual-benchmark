"""Typed loaders and domain helpers for locked RM-AI-DET-001 aggregate results."""

from __future__ import annotations

import json
import pathlib
from dataclasses import dataclass

ASCII_SENTENCE_STOPS = frozenset({".", "?", "!"})
NON_ASCII_SOUTH_ASIAN_STOPS = frozenset({"\u0964", "\u0965", "\u06d4"})


def effective_words_per_window(window_tokens: int, fertility_tok_per_word: float) -> float:
    """Compute effective words covered per encoder window: W_eff = S / phi(x)."""
    if window_tokens <= 0 or fertility_tok_per_word <= 0.0:
        raise ValueError("window_tokens and fertility_tok_per_word must be positive")
    return float(window_tokens) / float(fertility_tok_per_word)


def is_ascii_sentence_stop(ch: str) -> bool:
    """Return True if ch is an ASCII sentence-ending stop (., ?, !)."""
    return ch in ASCII_SENTENCE_STOPS


def is_non_ascii_south_asian_stop(ch: str) -> bool:
    """Return True if ch is Devanagari/Bengali danda (U+0964/U+0965) or Urdu full stop (U+06D4)."""
    return ch in NON_ASCII_SOUTH_ASIAN_STOPS


@dataclass(frozen=True)
class StudyResults:
    """Container for locked aggregate study artifacts without raw third-party texts."""

    main: dict
    kill_test: dict
    word_initial_controls: list[dict]


def load_main_results(results_dir: pathlib.Path) -> dict:
    """Load frozen main_analysis_results.json."""
    fp = results_dir / "main_analysis_results.json"
    return json.loads(fp.read_text(encoding="utf-8"))


def load_kill_test_report(results_dir: pathlib.Path) -> dict:
    """Load frozen feasibility pre-study report.json."""
    fp = results_dir / "kill_test" / "report.json"
    return json.loads(fp.read_text(encoding="utf-8"))


def load_word_initial_controls(results_dir: pathlib.Path) -> list[dict]:
    """Load per-document metadata and NLL control rows from qwen3_word_initial_control.jsonl."""
    fp = results_dir / "qwen3_word_initial_control.jsonl"
    rows: list[dict] = []
    for ln in fp.read_text(encoding="utf-8").splitlines():
        if ln.strip():
            rows.append(json.loads(ln))
    return rows
