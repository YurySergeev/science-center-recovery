"""The results files and the lookups the pages use."""
import pytest
from app import data
from app.labels import COLORS, GRAY, color_for, fy, rule_words


def test_manifest_files_exist():
    for f in data.load("manifest")["files"]:
        assert (data.RESULTS / f).exists()


def test_default_patterns_are_the_reports():
    s = data.pattern_setting("dtw", 3, True)
    assert [(g["label"], g["n"]) for g in s["groups"]] == [("Grew", 16), ("Recovered", 87), ("Still below", 42)]
    assert data.pattern_setting("dtw", 7, True) is None


@pytest.mark.parametrize("key", sorted(data.load("patterns")["settings"]))
def test_every_setting_covers_all_145(key):
    s = data.load("patterns")["settings"][key]
    assert sum(g["n"] for g in s["groups"]) == 145
    assert len(s["groups"]) <= s["K"]


def test_every_choice_on_the_pages_has_a_result():
    pat, pr, fc = data.load("patterns"), data.load("predict"), data.load("forecast")
    for d in pat["distances"]:
        for K in pat["K"]:
            for cap in pat["cap"]:
                assert data.pattern_setting(d, K, cap) is not None
    for m in pr["models"]:
        for left_out in pr["left_out"]:
            assert data.predict_run(m, left_out) is not None
    for m in fc["models"]:
        for s in (fc["strengths"] if m == "reversion_trend" else [None]):
            assert data.forecast_run(m, s) is not None
    assert data.predict_run("LightGBM", "none")["macro_f1"] == 0.463


def test_rules_table_filters():
    t = data.rules_table(5, 0.0, 1.2, 0.05, "All patterns")
    assert len(t) == 43 and list(t.columns) == data.RULE_COLUMNS
    assert t["Lift"].is_monotonic_decreasing
    assert len(data.rules_table(5, 0.0, 1.2, 0.05, "Grew")) == 8
    assert len(data.rules_table(20, 0.0, 1.2, 0.05, "All patterns")) == 4
    assert data.rules_table(5, 1.0, 3.0, 0.001, "All patterns").empty


def test_tables_for_the_pages():
    comp = data.composition_table(data.pattern_setting("euclidean", 6, False))
    assert "fewer than 5" in comp["FY23-25 median"].tolist()
    assert list(comp.columns) == ["Group", "Organizations", "From Recovered", "From Still below", "From Grew",
                                  "FY23-25 median"]
    bt = data.backtest_table(data.forecast_run("reversion_trend", 0.5))
    assert bt["Pattern"].tolist() == ["All organizations", "Recovered", "Still below", "Grew"]
    assert bt.iloc[0]["1 year ahead"] == "0.84 (n=317)"
    f1 = data.f1_table([("LightGBM", data.predict_run("LightGBM", "none"))])
    assert list(f1.columns) == ["Model", "F1 Recovered", "F1 Still below", "F1 Grew", "AUC"]


def test_labels():
    assert fy(2025) == "FY25"
    assert color_for("Recovered") == color_for("Recovered A") == COLORS["Recovered"]
    assert color_for("Recovered B") not in (COLORS["Recovered"], GRAY)
    assert color_for("Still below") == COLORS["Still below"]
    assert color_for("Still below B") not in (COLORS["Still below"], GRAY)
    assert rule_words("inst_type=children") == "institution type: children's museum"
    assert rule_words("baseline_attendance=high") == "pre-pandemic attendance: high"
