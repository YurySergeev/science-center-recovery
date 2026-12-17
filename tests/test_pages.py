"""Open every page with Streamlit's test runner and try the edge settings."""
from pathlib import Path
from streamlit.testing.v1 import AppTest

HOME = str(Path(__file__).resolve().parents[1] / "app" / "Home.py")


def _run(page: str | None = None) -> AppTest:
    at = AppTest.from_file(HOME, default_timeout=60).run()
    if page:
        at.switch_page(page).run()
    assert not at.exception, at.exception
    return at


def test_home():
    at = _run()
    assert [str(m.value) for m in at.metric] == ["8", "402", "145", "3"]


def test_patterns_default_and_edge_setting():
    at = _run("pages/1_Recovery_patterns.py")
    assert str(at.metric[0].value) == "3"
    at.radio[0].set_value("euclidean")
    at.select_slider[0].set_value(6)
    at.toggle[0].set_value(False)
    at.run()
    assert not at.exception, at.exception
    assert any("Not drawn" in c.value for c in at.caption)


def test_predict_with_money_left_out():
    at = _run("pages/2_What_predicts_recovery.py")
    at.selectbox[1].set_value("money").run()
    assert not at.exception, at.exception
    assert any("Without money" in c.value for c in at.caption)


def test_rules_filters():
    at = _run("pages/3_Association_rules.py")
    assert str(at.metric[0].value) == "43"
    at.slider[0].set_value(20).run()
    assert str(at.metric[0].value) == "4"
    at.radio[0].set_value("Grew").run()
    assert not at.exception, at.exception


def test_forecast_models():
    at = _run("pages/4_Forecasting.py")
    at.select_slider[0].set_value(0.7).run()
    assert not at.exception, at.exception
    at.selectbox[0].set_value("baseline").run()
    assert not at.exception, at.exception
    assert len(at.select_slider) == 0            # the strength only applies to bounce-back + trend
