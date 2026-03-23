"""Plotly chart builders.

Takes DataFrames and returns Plotly figures.
No direct Streamlit calls except st.plotly_chart.
"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ---------------------------------------------------------------------------
# Colour palette
# ---------------------------------------------------------------------------
BLUE = "#58A6FF"
GREEN = "#2EA043"
RED = "#DA3633"
GOLD = "#D4A843"

# ---------------------------------------------------------------------------
# Dark theme defaults
# ---------------------------------------------------------------------------
_DARK_BG = "#0D1117"
_DARK_PLOT = "#161B22"
_DARK_GRID = "#21262D"
_DARK_TEXT = "#E6EDF3"

_BASE_LAYOUT = dict(
    template="plotly_dark",
    paper_bgcolor=_DARK_BG,
    plot_bgcolor=_DARK_PLOT,
    font=dict(family="JetBrains Mono, monospace", size=12, color=_DARK_TEXT),
    margin=dict(l=40, r=12, t=40, b=30),
    showlegend=True,
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
)

_AXIS_STYLE = dict(
    gridcolor=_DARK_GRID,
    linecolor=_DARK_GRID,
)

_GRID_STYLE = dict(
    showgrid=True,
    gridcolor="rgba(33, 38, 45, 0.6)",
    linecolor=_DARK_GRID,
    zeroline=False,
)


def _fmt_billions(val: float) -> str:
    """Format a number as $X.XB."""
    return f"${val / 1e9:.1f}B"


# ---------------------------------------------------------------------------
# 1. Price & Volume chart (candlestick + volume bars)
# ---------------------------------------------------------------------------
def price_chart(df: pd.DataFrame) -> go.Figure:
    """Two-panel chart: candlestick price on top, volume bars on bottom."""
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.03,
        row_heights=[0.7, 0.3],
    )

    fig.add_trace(
        go.Candlestick(
            x=df.index,
            open=df["Open"],
            high=df["High"],
            low=df["Low"],
            close=df["Close"],
            increasing_line_color=GREEN,
            decreasing_line_color=RED,
            name="Price",
        ),
        row=1, col=1,
    )

    colors = [
        GREEN if c >= o else RED
        for c, o in zip(df["Close"], df["Open"])
    ]
    fig.add_trace(
        go.Bar(
            x=df.index,
            y=df["Volume"],
            marker_color=colors,
            opacity=0.5,
            name="Volume",
            showlegend=False,
        ),
        row=2, col=1,
    )

    fig.update_layout(
        **_BASE_LAYOUT,
        title="Price & Volume — 12 months",
        xaxis_rangeslider_visible=False,
        height=500,
    )
    # Apply dark grid/line colours to both panels
    fig.update_yaxes(title_text="Price", row=1, col=1, **_GRID_STYLE)
    fig.update_yaxes(title_text="Volume", row=2, col=1, **_GRID_STYLE)
    fig.update_xaxes(row=1, col=1, **_GRID_STYLE)
    fig.update_xaxes(row=2, col=1, **_GRID_STYLE)

    return fig


# ---------------------------------------------------------------------------
# 2. Revenue vs Net Income — grouped bar
# ---------------------------------------------------------------------------
def revenue_income_chart(income_stmt: pd.DataFrame) -> go.Figure | None:
    """Grouped bar chart of Revenue and Net Income for the last 4 quarters.

    Returns None if required rows are missing.
    """
    if "Total Revenue" not in income_stmt.index or "Net Income" not in income_stmt.index:
        return None

    # Take last 4 quarters, reverse to chronological order
    cols = income_stmt.columns[:4][::-1]
    revenue = income_stmt.loc["Total Revenue", cols]
    net_income = income_stmt.loc["Net Income", cols]

    if revenue.isna().all() or net_income.isna().all():
        return None

    labels = [d.strftime("%b %Y") for d in cols]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=labels, y=revenue.values,
        name="Revenue", marker_color=BLUE,
        text=[_fmt_billions(v) for v in revenue.values],
        textposition="outside",
    ))
    fig.add_trace(go.Bar(
        x=labels, y=net_income.values,
        name="Net Income", marker_color=GREEN,
        text=[_fmt_billions(v) for v in net_income.values],
        textposition="outside",
    ))

    fig.update_layout(
        **_BASE_LAYOUT,
        title="Revenue vs Net Income — last 4 quarters",
        barmode="group",
        height=420,
    )
    fig.update_yaxes(tickformat="$.2s", **_GRID_STYLE)
    fig.update_xaxes(**_GRID_STYLE)

    return fig


# ---------------------------------------------------------------------------
# 3. EPS Trend — line chart
# ---------------------------------------------------------------------------
def eps_trend_chart(income_stmt: pd.DataFrame) -> go.Figure | None:
    """Line chart of Basic EPS over the last 4 quarters.

    Returns None if Basic EPS row is missing.
    """
    if "Basic EPS" not in income_stmt.index:
        return None

    cols = income_stmt.columns[:4][::-1]
    eps = income_stmt.loc["Basic EPS", cols]

    if eps.isna().all():
        return None

    labels = [d.strftime("%b %Y") for d in cols]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=labels, y=eps.values,
        mode="lines+markers",
        name="Basic EPS",
        line=dict(color=BLUE, width=2.5),
        marker=dict(size=8, color=BLUE),
    ))

    # Horizontal reference line at y=0
    fig.add_hline(
        y=0,
        line_dash="dash",
        line_color="rgba(255,255,255,0.3)",
        line_width=1,
    )

    fig.update_layout(
        **_BASE_LAYOUT,
        title="EPS Trend — last 4 quarters",
        height=420,
    )
    fig.update_yaxes(title_text="EPS ($)", **_GRID_STYLE)
    fig.update_xaxes(**_GRID_STYLE)

    return fig


# ---------------------------------------------------------------------------
# 4. FCF vs Net Income — grouped bar
# ---------------------------------------------------------------------------
def fcf_vs_income_chart(
    income_stmt: pd.DataFrame,
    cash_flow: pd.DataFrame,
) -> go.Figure | None:
    """Grouped bar chart of Net Income and Free Cash Flow for the last 4 quarters.

    Returns None if required rows are missing.
    """
    if "Net Income" not in income_stmt.index:
        return None
    if "Free Cash Flow" not in cash_flow.index:
        return None

    # Use the intersection of available quarter dates (last 4)
    common_cols = income_stmt.columns.intersection(cash_flow.columns)
    if len(common_cols) == 0:
        return None

    cols = common_cols[:4][::-1]
    net_income = income_stmt.loc["Net Income", cols]
    fcf = cash_flow.loc["Free Cash Flow", cols]

    if net_income.isna().all() and fcf.isna().all():
        return None

    labels = [d.strftime("%b %Y") for d in cols]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=labels, y=net_income.values,
        name="Net Income", marker_color=BLUE,
        text=[_fmt_billions(v) if pd.notna(v) else "" for v in net_income.values],
        textposition="outside",
    ))
    fig.add_trace(go.Bar(
        x=labels, y=fcf.values,
        name="Free Cash Flow", marker_color=GREEN,
        text=[_fmt_billions(v) if pd.notna(v) else "" for v in fcf.values],
        textposition="outside",
    ))

    fig.update_layout(
        **_BASE_LAYOUT,
        title="FCF vs Net Income — last 4 quarters",
        barmode="group",
        height=420,
    )
    fig.update_yaxes(tickformat="$.2s", **_GRID_STYLE)
    fig.update_xaxes(**_GRID_STYLE)

    return fig
