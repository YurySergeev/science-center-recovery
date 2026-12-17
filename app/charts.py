"""plotly charts: results in, figure out. No Streamlit here; tested in tests/test_charts.py."""
import plotly.graph_objects as go
from app.labels import ACCENT, COLORS, GRAY, INK, PATTERNS, color_for, fy

INDEX_TITLE = "Attendance index (1.0 = FY17-19 average)"
MARGIN = dict(l=10, r=10, t=30, b=10)
FONT = dict(family="Archivo, Arial, sans-serif", color=INK)
KIND_COLORS = {"reference": GRAY, "model": COLORS["Recovered"], "chosen": ACCENT}


def _style(fig: go.Figure, height: int) -> go.Figure:
    fig.update_layout(height=height, margin=MARGIN, font=FONT, plot_bgcolor="white", paper_bgcolor="white",
                      legend=dict(orientation="h", y=-0.18))
    fig.update_xaxes(showgrid=False, linecolor="#cccccc")
    fig.update_yaxes(gridcolor="#eeeeee", zeroline=False)
    return fig


def _rgba(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{alpha})"


def _index_axes(fig: go.Figure, years) -> None:
    ticks = sorted({int(y) for y in years})
    fig.add_hline(y=1.0, line_dash="dot", line_color="#999999")
    fig.update_xaxes(tickvals=ticks, ticktext=[fy(y) for y in ticks])
    fig.update_yaxes(title=INDEX_TITLE)


def median_curves(years: list[int], curves: list[tuple[str, dict]], band: bool = True) -> go.Figure:
    """One median line per (label, curve summary), with its middle half shaded when band is True.
    Suppressed curves are skipped; years with too few organizations (None) leave a gap."""
    fig = go.Figure()
    for label, c in curves:
        if c.get("suppressed"):
            continue
        color = color_for(label)
        if band:
            fig.add_trace(go.Scatter(x=years, y=c["q75"], mode="lines", line=dict(width=0), showlegend=False,
                                     hoverinfo="skip", legendgroup=label))
            fig.add_trace(go.Scatter(x=years, y=c["q25"], mode="lines", line=dict(width=0), fill="tonexty",
                                     fillcolor=_rgba(color, 0.15), showlegend=False, hoverinfo="skip",
                                     legendgroup=label))
        fig.add_trace(go.Scatter(x=years, y=c["median"], mode="lines+markers", line=dict(color=color, width=3),
                                 name=f"{label} ({c['n']})", legendgroup=label,
                                 hovertemplate=f"{label}: %{{y:.2f}}<extra></extra>"))
    _index_axes(fig, years)
    return _style(fig, 430)


def scores_bar(rows: list[tuple[str, dict, str]]) -> go.Figure:
    """Macro F1 with one standard deviation per (label, scores, kind); kind 'reference' gray, 'model' blue,
    'chosen' in the accent red. First row at the top."""
    fig = go.Figure(go.Bar(
        x=[s["macro_f1"] for _, s, _ in rows], y=[label for label, _, _ in rows], orientation="h",
        error_x=dict(type="data", array=[s["macro_f1_sd"] for _, s, _ in rows], color="#555555"),
        marker_color=[KIND_COLORS[k] for _, _, k in rows],
        text=[f"{s['macro_f1']:.2f}" for _, s, _ in rows], textposition="inside", insidetextanchor="start",
        hovertemplate="%{y}: %{x:.3f}<extra></extra>"))
    fig.update_xaxes(title="Macro F1 (higher is better)", range=[0, 0.7])
    fig.update_yaxes(autorange="reversed")
    return _style(fig, 60 + 45 * len(rows))


def confusion(conf: dict) -> go.Figure:
    """Counts of true (rows) against predicted (columns) patterns."""
    labels, m = conf["labels"], conf["matrix"]
    fig = go.Figure(go.Heatmap(z=m, x=labels, y=labels, colorscale="Blues", showscale=False, text=m,
                               texttemplate="%{text}",
                               hovertemplate="true %{y}, predicted %{x}: %{z}<extra></extra>"))
    fig.update_xaxes(title="Predicted pattern")
    fig.update_yaxes(title="True pattern", autorange="reversed")
    return _style(fig, 330)


def shap_bars(shap: dict) -> go.Figure:
    """Mean |SHAP| per trait group (rows) and pattern (bars), the biggest total at the top."""
    order = sorted(shap, key=lambda g: sum(shap[g].values()))
    fig = go.Figure()
    for p in PATTERNS:
        fig.add_trace(go.Bar(x=[shap[g].get(p, 0) for g in order], y=order, orientation="h", name=p,
                             marker_color=COLORS[p], hovertemplate=f"{p}: %{{x:.3f}}<extra></extra>"))
    fig.update_layout(barmode="group")
    fig.update_xaxes(title="Mean |SHAP value| (how far the traits move the prediction)")
    return _style(fig, 80 + 55 * len(order))


def mix_bar(bins: list[dict]) -> go.Figure:
    """Stacked shares of each pattern within each bin. Bins under 5 organizations (shares None) are left out."""
    shown = [b for b in bins if b["shares"] is not None]
    labels = [f"{b['bin']} (n={b['n']})" for b in shown]
    fig = go.Figure()
    for p in PATTERNS:
        values = [b["shares"][p] for b in shown]
        fig.add_trace(go.Bar(x=values, y=labels, orientation="h", name=p, marker_color=COLORS[p],
                             text=[f"{v:.0%}" for v in values], textposition="inside", textangle=0,
                             hovertemplate=f"{p}: %{{x:.0%}}<extra></extra>"))
    fig.update_layout(barmode="stack", uniformtext=dict(minsize=10, mode="hide"), legend_traceorder="normal")
    fig.update_xaxes(tickformat=".0%", range=[0, 1])
    fig.update_yaxes(autorange="reversed")
    return _style(fig, 90 + 40 * len(shown))


def forecast_chart(years: list[int], history: list[dict], forecast: list[dict]) -> go.Figure:
    """Each pattern's median curve (overview.json patterns), then the median of its members' forecasts (dashed)
    with the median range shaded. forecast: one run's rows (pattern, fy, median, low, high)."""
    fig = go.Figure()
    shown = list(years)
    for h in history:
        label, color = h["label"], color_for(h["label"])
        fig.add_trace(go.Scatter(x=years, y=h["median"], mode="lines+markers", line=dict(color=color, width=3),
                                 name=label, legendgroup=label, hovertemplate=f"{label}: %{{y:.2f}}<extra></extra>"))
        rows = sorted((f for f in forecast if f["pattern"] == label and f["median"] is not None),
                      key=lambda f: f["fy"])
        if not rows:
            continue
        fx = [f["fy"] for f in rows]
        shown += fx
        start = h["median"][-1]
        fig.add_trace(go.Scatter(x=[years[-1], *fx], y=[start, *[f["high"] for f in rows]], mode="lines",
                                 line=dict(width=0), showlegend=False, hoverinfo="skip", legendgroup=label))
        fig.add_trace(go.Scatter(x=[years[-1], *fx], y=[start, *[f["low"] for f in rows]], mode="lines",
                                 line=dict(width=0), fill="tonexty",
                                 fillcolor=_rgba(color, 0.15), showlegend=False, hoverinfo="skip",
                                 legendgroup=label))
        fig.add_trace(go.Scatter(x=[years[-1], *fx], y=[start, *[f["median"] for f in rows]],
                                 mode="lines+markers", line=dict(color=color, width=3, dash="dash"),
                                 showlegend=False, legendgroup=label,
                                 hovertemplate=f"{label} forecast: %{{y:.2f}}<extra></extra>"))
    _index_axes(fig, shown)
    return _style(fig, 460)
