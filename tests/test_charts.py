"""Chart builders on made-up results."""
from app import charts
from app.labels import ACCENT, GRAY

YEARS = [2019, 2020, 2021]
CURVE = {"n": 10, "n_year": [10, 10, 4], "median": [1.0, 0.5, None], "q25": [0.9, 0.4, None],
         "q75": [1.1, 0.6, None], "suppressed": False}


def test_median_curves_skip_suppressed_groups():
    fig = charts.median_curves(YEARS, [("Recovered", CURVE), ("Grew A", {"n": 3, "suppressed": True})])
    assert len(fig.data) == 3                                  # band (2 traces) + line, Recovered only
    assert fig.data[2].name == "Recovered (10)"
    assert len(charts.median_curves(YEARS, [("Recovered", CURVE)], band=False).data) == 1


def test_scores_bar_colors_the_chosen_model():
    s = {"macro_f1": 0.46, "macro_f1_sd": 0.09}
    fig = charts.scores_bar([("Guess", s, "reference"), ("LightGBM", s, "chosen")])
    assert list(fig.data[0].marker.color) == [GRAY, ACCENT]


def test_confusion_heatmap():
    fig = charts.confusion({"labels": ["Recovered", "Grew"], "matrix": [[5, 1], [2, 3]]})
    assert [list(row) for row in fig.data[0].z] == [[5, 1], [2, 3]]


def test_shap_bars_put_the_biggest_trait_on_top():
    fig = charts.shap_bars({"size": {"Recovered": 0.3, "Still below": 0.4, "Grew": 1.0},
                            "region": {"Recovered": 0.1, "Still below": 0.1, "Grew": 0.1}})
    assert len(fig.data) == 3 and list(fig.data[0].y) == ["region", "size"]


def test_mix_bar_leaves_out_small_bins():
    bins = [{"bin": "a", "n": 12, "shares": {"Recovered": 0.5, "Still below": 0.25, "Grew": 0.25}},
            {"bin": "b", "n": 3, "shares": None}]
    fig = charts.mix_bar(bins)
    assert len(fig.data) == 3 and list(fig.data[0].y) == ["a (n=12)"]


def test_forecast_chart_joins_history_and_forecast():
    history = [{"label": "Recovered", "n": 10, "median": [1.0, 0.5, 0.9]}]
    rows = [{"pattern": "Recovered", "fy": 2022, "n": 10, "median": 1.0, "low": 0.8, "high": 1.2}]
    fig = charts.forecast_chart(YEARS, history, rows)
    assert len(fig.data) == 4
    assert list(fig.data[3].x) == [2021, 2022] and list(fig.data[3].y) == [0.9, 1.0]


def test_forecast_range_starts_at_the_last_known_year():
    history = [{"label": "Recovered", "n": 10, "median": [1.0, 0.5, 0.9]}]
    rows = [{"pattern": "Recovered", "fy": 2022, "n": 10, "median": 1.0, "low": 0.8, "high": 1.2}]
    fig = charts.forecast_chart(YEARS, history, rows)
    assert list(fig.data[1].y) == [0.9, 1.2] and list(fig.data[2].y) == [0.9, 0.8]


def test_stacked_bars_list_patterns_in_order():
    bins = [{"bin": "a", "n": 12, "shares": {"Recovered": 0.5, "Still below": 0.25, "Grew": 0.25}}]
    assert charts.mix_bar(bins).layout.legend.traceorder == "normal"
