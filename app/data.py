"""Read the results files (results/*.json). Plain Python, no Streamlit; tested in tests/test_data.py.

The app never fits a model. Each choice on a page looks up a result that the export script in the private
project computed ahead of time from the survey data (which is not in this repository)."""
import json
from functools import lru_cache
from pathlib import Path
import pandas as pd
from app.labels import HORIZONS, PATTERNS, rule_words

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
RULE_COLUMNS = ["If", "Then", "Matches", "Confidence", "Lift", "Pattern overall", "p", "Found again"]


@lru_cache(maxsize=None)
def load(name: str) -> dict:
    """results/<name>.json, read once."""
    return json.loads((RESULTS / f"{name}.json").read_text(encoding="utf-8"))


def setting_key(distance: str, K: int, cap: bool) -> str:
    """'dtw-3-cap': the key of one clustering setting in patterns.json."""
    return f"{distance}-{K}-{'cap' if cap else 'nocap'}"


def pattern_setting(distance: str, K: int, cap: bool) -> dict | None:
    """One clustering setting, or None when that combination was not computed."""
    return load("patterns")["settings"].get(setting_key(distance, K, cap))


def predict_run(model: str, left_out: str) -> dict | None:
    """One model with one trait group left out ('none' = all traits), or None."""
    return load("predict")["runs"].get(f"{model}|{left_out}")


def forecast_key(model: str, strength: float | None = None) -> str:
    return f"{model}|{strength}" if model == "reversion_trend" else model


def forecast_run(model: str, strength: float | None = None) -> dict | None:
    """One forecasting model (with its bounce-back strength for reversion_trend), or None."""
    return load("forecast")["runs"].get(forecast_key(model, strength))


def composition_table(setting: dict) -> pd.DataFrame:
    """One row per group: its size, how many members each final pattern gave it, and its FY23-25 median."""
    rows = [{"Group": g["label"], "Organizations": g["n"],
             **{f"From {p}": g["composition"][p] for p in PATTERNS},
             "FY23-25 median": "fewer than 5" if g["late_median"] is None else f"{g['late_median']:.2f}"}
            for g in setting["groups"]]
    return pd.DataFrame(rows)


def rules_table(min_n: int, min_confidence: float, min_lift: float, max_p: float, pattern: str) -> pd.DataFrame:
    """The rules that pass the filters, highest lift first. pattern: 'All patterns' or one pattern name."""
    rows = []
    for r in load("rules")["rules"]:
        if (r["n_both"] < min_n or r["confidence"] < min_confidence or r["lift"] < min_lift or r["p"] >= max_p
                or pattern not in ("All patterns", r["then"])):
            continue
        rows.append({"If": " and ".join(rule_words(i) for i in r["if"]), "Then": r["then"],
                     "Matches": f"{r['n_both']} of {r['n_if']}", "Confidence": r["confidence"], "Lift": r["lift"],
                     "Pattern overall": r["base_rate"], "p": r["p"], "Found again": r["found_again"]})
    table = pd.DataFrame(rows, columns=RULE_COLUMNS)
    return table.sort_values(["Lift", "Confidence"], ascending=False, ignore_index=True)


def backtest_table(run: dict) -> pd.DataFrame:
    """Errors on known years as text, one row per pattern (all organizations first): 'MASE (n=...)' per horizon."""
    cells: dict = {}
    for b in run["backtest"]:
        cells.setdefault(b["pattern"], {})[HORIZONS[b["horizon"]]] = (
            "fewer than 5" if b["mase"] is None else f"{b['mase']:.2f} (n={b['n']})")
    order = [p for p in ["all", *PATTERNS] if p in cells]
    return pd.DataFrame([{"Pattern": "All organizations" if p == "all" else p, **cells[p]} for p in order])


def f1_table(rows: list[tuple[str, dict]]) -> pd.DataFrame:
    """F1 per pattern and AUC for (label, scores) rows, as text with 2 decimals."""
    return pd.DataFrame([{"Model": label, **{f"F1 {p}": f"{s['f1'][p]:.2f}" for p in PATTERNS},
                          "AUC": f"{s['auc']:.2f}"} for label, s in rows])
