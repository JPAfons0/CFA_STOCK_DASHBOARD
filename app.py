"""CFA Stock Analysis Dashboard — Streamlit entry point."""

from __future__ import annotations

import json
import pathlib

import pandas as pd
import streamlit as st

from charts import (
    eps_trend_chart,
    fcf_vs_income_chart,
    price_chart,
    revenue_income_chart,
)
from data import get_company_info, get_financials, get_price_history
from education import EDUCATION
from metrics import (
    SECTOR_BENCHMARKS,
    compute_all_metrics,
    compute_cash_flow_metrics,
    compute_financial_health_metrics,
    compute_profitability_metrics,
    compute_valuation_metrics,
)

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="CFA Stock Analysis Dashboard",
    page_icon="📊",
    layout="wide",
)

# ---------------------------------------------------------------------------
# Custom CSS injection
# ---------------------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=JetBrains+Mono:wght@400;500;700&display=swap');

/* ── Global ── */
[data-testid="stAppViewContainer"] {
    background: linear-gradient(180deg, #0D1117 0%, #0F1419 100%);
    font-family: 'JetBrains Mono', monospace;
}
[data-testid="stHeader"] {
    background: transparent !important;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: #0D1117;
    border-right: 1px solid #21262D;
}
[data-testid="stSidebar"] .stButton button {
    background: transparent;
    color: #8B949E;
    border: 1px solid #30363D;
    transition: all 0.2s ease;
}
[data-testid="stSidebar"] .stButton button:hover {
    background: rgba(212, 168, 67, 0.1);
    border-color: #D4A843;
    color: #D4A843;
}

/* ── Typography ── */
h1 {
    font-family: 'DM Serif Display', serif !important;
    font-size: clamp(1.4rem, 4vw, 2.2rem) !important;
    color: #E6EDF3 !important;
}
h2 {
    font-family: 'DM Serif Display', serif !important;
    font-size: clamp(1.1rem, 3vw, 1.5rem) !important;
    color: #E6EDF3 !important;
}
h3 {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: clamp(0.95rem, 2.5vw, 1.17rem) !important;
    color: #E6EDF3 !important;
}
.stCaption p {
    color: #8B949E !important;
}

/* ── Metric cards (bordered containers) ── */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(135deg, rgba(22, 27, 34, 0.8), rgba(13, 17, 23, 0.9)) !important;
    border: 1px solid #30363D !important;
    border-left: 3px solid #D4A843 !important;
    border-radius: 8px !important;
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    transition: all 0.2s ease;
}
[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: rgba(212, 168, 67, 0.4) !important;
    border-left-color: #D4A843 !important;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
    transform: translateY(-1px);
}

/* ── Expanders ── */
[data-testid="stExpander"] {
    border: 1px solid #21262D !important;
    border-radius: 8px !important;
    background: #0D1117;
}
[data-testid="stExpander"] summary {
    font-family: 'DM Serif Display', serif;
    font-size: 1.1rem;
    color: #D4A843 !important;
}
[data-testid="stExpander"] summary:hover {
    color: #E6C76A !important;
}

/* ── Dividers ── */
hr {
    border: none !important;
    border-top: 1px solid rgba(212, 168, 67, 0.25) !important;
}

/* ── Buttons ── */
.stButton button {
    border-radius: 6px !important;
    transition: all 0.2s ease;
}
.stDownloadButton button {
    border: 1px solid #D4A843 !important;
    color: #D4A843 !important;
    background: transparent !important;
    border-radius: 6px !important;
    transition: all 0.2s ease;
}
.stDownloadButton button:hover {
    background: #D4A843 !important;
    color: #0D1117 !important;
}

/* ── Text inputs ── */
[data-testid="stTextInput"] input {
    background: #161B22 !important;
    border: 1px solid #30363D !important;
    color: #E6EDF3 !important;
    font-family: 'JetBrains Mono', monospace !important;
    border-radius: 6px !important;
}
[data-testid="stTextInput"] input:focus {
    border-color: #D4A843 !important;
    box-shadow: 0 0 0 1px rgba(212, 168, 67, 0.3) !important;
}

/* ── Dataframe ── */
[data-testid="stDataFrame"] {
    border: 1px solid #21262D;
    border-radius: 8px;
}

/* ── Popover ── */
[data-testid="stPopoverBody"] {
    background: #161B22 !important;
    border: 1px solid #30363D !important;
    border-radius: 8px !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar {
    width: 8px;
    height: 8px;
}
::-webkit-scrollbar-track {
    background: #0D1117;
}
::-webkit-scrollbar-thumb {
    background: #30363D;
    border-radius: 4px;
}
::-webkit-scrollbar-thumb:hover {
    background: #D4A843;
}

/* ── Metric delta ── */
[data-testid="stMetricDelta"] {
    font-family: 'JetBrains Mono', monospace !important;
}

/* ── Section header helper ── */
.section-header {
    border-bottom: 2px solid rgba(212, 168, 67, 0.3);
    padding-bottom: 0.5rem;
    margin: 1.5rem 0 1rem 0;
}
.section-header h2 {
    font-family: 'DM Serif Display', serif !important;
    margin: 0 !important;
    color: #E6EDF3 !important;
}

/* ── Empty state ── */
.empty-state {
    text-align: center;
    padding: 4rem 2rem;
    border: 1px dashed #30363D;
    border-radius: 12px;
    margin: 2rem 0;
}

/* ══════════════════════════════════════════════════════════
   MOBILE RESPONSIVE — max-width: 640px
   ══════════════════════════════════════════════════════════ */
@media (max-width: 640px) {
    /* Stack all column layouts vertically */
    [data-testid="stHorizontalBlock"] {
        flex-direction: column !important;
        gap: 0.5rem !important;
    }
    [data-testid="stColumn"] {
        width: 100% !important;
        flex: 1 1 100% !important;
        min-width: 0 !important;
    }

    /* Constrain chart height */
    [data-testid="stPlotlyChart"] {
        max-height: 300px !important;
        overflow: hidden !important;
    }
    [data-testid="stPlotlyChart"] > div {
        max-height: 300px !important;
    }

    /* Constrain peer table */
    [data-testid="stDataFrame"],
    [data-testid="stDataFrame"] iframe {
        max-height: 400px !important;
    }

    /* Reduce page padding */
    .block-container {
        padding-left: 1rem !important;
        padding-right: 1rem !important;
        padding-top: 1rem !important;
    }

    /* Tighter metric card padding */
    [data-testid="stVerticalBlockBorderWrapper"] {
        padding: 0.5rem !important;
    }

    /* Section header spacing */
    .section-header {
        margin: 1rem 0 0.75rem 0;
    }

    /* 44px minimum touch targets (Apple HIG / WCAG 2.5.5) */
    .stButton button,
    .stDownloadButton button {
        min-height: 44px !important;
        min-width: 44px !important;
        padding: 0.5rem 1rem !important;
        font-size: 0.9rem !important;
    }
    [data-testid="stPopover"] button {
        min-height: 44px !important;
    }
    [data-testid="stExpander"] summary {
        min-height: 44px !important;
        display: flex !important;
        align-items: center !important;
    }

    /* Prevent iOS auto-zoom on input focus */
    [data-testid="stTextInput"] input {
        min-height: 44px !important;
        font-size: 16px !important;
    }

    /* Shrink metric component text */
    [data-testid="stMetricValue"] {
        font-size: 1.4rem !important;
    }
    [data-testid="stMetricLabel"] {
        font-size: 0.75rem !important;
    }

    /* Popover fills mobile width */
    [data-testid="stPopoverBody"] {
        max-width: 90vw !important;
        width: 90vw !important;
    }

    /* Sidebar constrain */
    [data-testid="stSidebar"] {
        min-width: 240px !important;
        max-width: 280px !important;
    }

    /* Empty state compact */
    .empty-state {
        padding: 2rem 1rem;
    }
}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Watchlist persistence
# ---------------------------------------------------------------------------
_WATCHLIST_PATH = pathlib.Path(__file__).parent / "watchlist.json"


def _load_watchlist() -> list[str]:
    """Load the watchlist from disk. Returns [] on any error."""
    try:
        data = json.loads(_WATCHLIST_PATH.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return [str(t).upper() for t in data if isinstance(t, str)]
    except Exception:
        pass
    return []


def _save_watchlist(tickers: list[str]) -> None:
    """Persist the watchlist to disk."""
    try:
        _WATCHLIST_PATH.write_text(
            json.dumps(tickers, indent=2), encoding="utf-8"
        )
    except Exception:
        pass


# Initialise session state
if "watchlist" not in st.session_state:
    st.session_state.watchlist = _load_watchlist()

# ---------------------------------------------------------------------------
# Sidebar — Watchlist
# ---------------------------------------------------------------------------
st.sidebar.header("Watchlist")

# Display saved tickers
for i, wt in enumerate(st.session_state.watchlist):
    col_tick, col_rm = st.sidebar.columns([3, 1])
    with col_tick:
        if st.button(wt, key=f"wl_go_{i}", use_container_width=True):
            st.query_params["ticker"] = wt
            st.rerun()
    with col_rm:
        if st.button("✕", key=f"wl_rm_{i}", use_container_width=True):
            st.session_state.watchlist.remove(wt)
            _save_watchlist(st.session_state.watchlist)
            st.rerun()

if not st.session_state.watchlist:
    st.sidebar.caption("No tickers saved yet.")

# ---------------------------------------------------------------------------
# Main title + search bar
# ---------------------------------------------------------------------------
st.markdown(
    '<h1 style="font-family: \'DM Serif Display\', serif; margin-bottom: 0.2rem;">'
    'CFA Stock Analysis Dashboard</h1>'
    '<p style="color: #8B949E; font-size: 0.85rem; margin-top: 0;">'
    'Fundamental analysis powered by CFA curriculum metrics</p>',
    unsafe_allow_html=True,
)

# Read default from query params (set by watchlist clicks)
default_ticker = st.query_params.get("ticker", "")

ticker_input = st.text_input(
    "Enter a stock ticker",
    value=default_ticker,
    placeholder="e.g. AAPL, MSFT, GOOG",
).strip().upper()

if not ticker_input:
    st.markdown(
        '<div class="empty-state">'
        '<p style="font-size: 2.5rem; margin-bottom: 0.5rem;">&#128200;</p>'
        '<h3 style="font-family: \'DM Serif Display\', serif; color: #E6EDF3; '
        'margin-bottom: 0.5rem;">Enter a Ticker to Begin</h3>'
        '<p style="color: #8B949E;">Type a symbol like AAPL, MSFT, or GOOG above</p>'
        '</div>',
        unsafe_allow_html=True,
    )
    st.stop()

# ---------------------------------------------------------------------------
# Sidebar — add to watchlist button (only when a ticker is loaded)
# ---------------------------------------------------------------------------
if ticker_input and ticker_input not in st.session_state.watchlist:
    if st.sidebar.button(f"+ Add {ticker_input} to watchlist", use_container_width=True):
        st.session_state.watchlist.append(ticker_input)
        _save_watchlist(st.session_state.watchlist)
        st.rerun()
elif ticker_input and ticker_input in st.session_state.watchlist:
    st.sidebar.caption(f"{ticker_input} is in your watchlist.")

# ---------------------------------------------------------------------------
# Fetch data
# ---------------------------------------------------------------------------
with st.spinner(f"Fetching data for **{ticker_input}**…"):
    info = get_company_info(ticker_input)

if info is None:
    st.error(f"Could not find data for **{ticker_input}**. Check the ticker and try again.")
    st.stop()

# ---------------------------------------------------------------------------
# Helper to safely pull fields
# ---------------------------------------------------------------------------

def _get(key: str, fallback: str = "N/A"):
    val = info.get(key)
    return fallback if val is None else val


# ---------------------------------------------------------------------------
# Company header card
# ---------------------------------------------------------------------------
price = _get("regularMarketPrice")
prev_close = info.get("regularMarketPreviousClose")
change = None
change_pct = None
if isinstance(price, (int, float)) and isinstance(prev_close, (int, float)) and prev_close:
    change = price - prev_close
    change_pct = (change / prev_close) * 100

st.divider()

col_name, col_price, col_change = st.columns([3, 1, 1])

with col_name:
    st.subheader(f"{_get('shortName')} ({ticker_input})")
    st.caption(
        f"{_get('sector')}  ·  {_get('industry')}  ·  {_get('exchange')}"
    )

with col_price:
    currency = _get("currency", "USD")
    if isinstance(price, (int, float)):
        st.metric(label="Price", value=f"{currency} {price:,.2f}")
    else:
        st.metric(label="Price", value="N/A")

with col_change:
    if change is not None and change_pct is not None:
        st.metric(
            label="Change",
            value=f"{change:+,.2f}",
            delta=f"{change_pct:+.2f}%",
        )
    else:
        st.metric(label="Change", value="N/A")

st.divider()

# ---------------------------------------------------------------------------
# Quick-info row
# ---------------------------------------------------------------------------
c1, c2, c3, c4 = st.columns(4)

with c1:
    mkt_cap = info.get("marketCap")
    if isinstance(mkt_cap, (int, float)):
        if mkt_cap >= 1_000_000_000_000:
            display = f"${mkt_cap / 1_000_000_000_000:.2f}T"
        elif mkt_cap >= 1_000_000_000:
            display = f"${mkt_cap / 1_000_000_000:.2f}B"
        elif mkt_cap >= 1_000_000:
            display = f"${mkt_cap / 1_000_000:.2f}M"
        else:
            display = f"${mkt_cap:,.0f}"
    else:
        display = "N/A"
    st.metric("Market Cap", display)

with c2:
    pe = info.get("trailingPE")
    st.metric("P/E (TTM)", f"{pe:.2f}" if isinstance(pe, (int, float)) else "N/A")

with c3:
    dy = info.get("dividendYield")
    st.metric(
        "Dividend Yield",
        f"{dy * 100:.2f}%" if isinstance(dy, (int, float)) else "N/A",
    )

with c4:
    beta = info.get("beta")
    st.metric("Beta", f"{beta:.2f}" if isinstance(beta, (int, float)) else "N/A")

# ---------------------------------------------------------------------------
# Business summary
# ---------------------------------------------------------------------------
summary = info.get("longBusinessSummary")
if summary:
    with st.expander("Business Summary"):
        st.write(summary)

# ---------------------------------------------------------------------------
# Metric display names, formatting, and colour thresholds
# ---------------------------------------------------------------------------
METRIC_CONFIG: dict[str, dict] = {
    # ── Valuation ──
    "pe_ratio":        {"name": "P/E Ratio",        "fmt": "ratio", "green": (None, 20),   "amber": (20, 35),    "red": (35, None)},
    "peg_ratio":       {"name": "PEG Ratio",        "fmt": "ratio", "green": (None, 1.5),  "amber": (1.5, 2.5),  "red": (2.5, None)},
    "ev_ebitda":       {"name": "EV / EBITDA",       "fmt": "ratio", "green": (None, 15),   "amber": (15, 25),    "red": (25, None)},
    "pb_ratio":        {"name": "P/B Ratio",        "fmt": "ratio", "green": (None, 3),    "amber": (3, 5),      "red": (5, None)},
    "ps_ratio":        {"name": "P/S Ratio",        "fmt": "ratio", "green": (None, 3),    "amber": (3, 7),      "red": (7, None)},
    "dividend_yield":  {"name": "Dividend Yield",   "fmt": "pct",   "green": (0.03, None), "amber": (0.01, 0.03),"red": (None, 0.01)},
    # ── Profitability ──
    "gross_margin":    {"name": "Gross Margin",     "fmt": "pct",   "green": (0.40, None), "amber": (0.20, 0.40),"red": (None, 0.20)},
    "operating_margin":{"name": "Operating Margin", "fmt": "pct",   "green": (0.20, None), "amber": (0.10, 0.20),"red": (None, 0.10)},
    "net_margin":      {"name": "Net Margin",       "fmt": "pct",   "green": (0.15, None), "amber": (0.05, 0.15),"red": (None, 0.05)},
    "roe":             {"name": "ROE",              "fmt": "pct",   "green": (0.15, None), "amber": (0.08, 0.15),"red": (None, 0.08)},
    "roa":             {"name": "ROA",              "fmt": "pct",   "green": (0.10, None), "amber": (0.05, 0.10),"red": (None, 0.05)},
    "roic":            {"name": "ROIC",             "fmt": "pct",   "green": (0.15, None), "amber": (0.08, 0.15),"red": (None, 0.08)},
    # ── Financial Health ──
    "debt_to_equity":  {"name": "Debt / Equity",    "fmt": "ratio", "green": (None, 0.5),  "amber": (0.5, 1.5),  "red": (1.5, None)},
    "current_ratio":   {"name": "Current Ratio",    "fmt": "ratio", "green": (1.5, None),  "amber": (1.0, 1.5),  "red": (None, 1.0)},
    "interest_coverage":{"name": "Interest Coverage","fmt": "ratio", "green": (5, None),    "amber": (2, 5),      "red": (None, 2)},
    "net_debt_ebitda": {"name": "Net Debt / EBITDA", "fmt": "ratio", "green": (None, 2),    "amber": (2, 4),      "red": (4, None)},
    # ── Cash Flow ──
    "fcf_yield":       {"name": "FCF Yield",        "fmt": "pct",   "green": (0.05, None), "amber": (0.02, 0.05),"red": (None, 0.02)},
    "fcf_conversion":  {"name": "FCF Conversion",   "fmt": "ratio", "green": (1.0, None),  "amber": (0.7, 1.0),  "red": (None, 0.7)},
    "capex_to_revenue":{"name": "Capex / Revenue",  "fmt": "pct",   "green": (None, 0.05), "amber": (0.05, 0.10),"red": (0.10, None)},
}


def _in_range(val: float, lo: float | None, hi: float | None) -> bool:
    """Check if val is within (lo, hi]. None means unbounded."""
    if lo is not None and val < lo:
        return False
    if hi is not None and val >= hi:
        return False
    return True


def _colour_dot(key: str, val: float | None) -> str:
    """Return an HTML colour dot based on metric thresholds."""
    if val is None:
        return ""
    cfg = METRIC_CONFIG.get(key)
    if cfg is None:
        return ""
    if _in_range(val, *cfg["green"]):
        return '<span style="color: #2EA043; font-size: 0.7rem;">&#9679;</span>'
    if _in_range(val, *cfg["amber"]):
        return '<span style="color: #D29922; font-size: 0.7rem;">&#9679;</span>'
    return '<span style="color: #DA3633; font-size: 0.7rem;">&#9679;</span>'


def _format_val(key: str, val: float | None) -> str:
    """Format a metric value for display."""
    if val is None:
        return "N/A"
    cfg = METRIC_CONFIG.get(key, {})
    if cfg.get("fmt") == "pct":
        return f"{val * 100:.2f}%"
    return f"{val:.2f}x"


def _format_benchmark(key: str, val: float) -> str:
    """Format a benchmark value for display."""
    cfg = METRIC_CONFIG.get(key, {})
    if cfg.get("fmt") == "pct":
        return f"{val * 100:.1f}%"
    return f"{val:.1f}x"


# Current company sector for benchmark lookup
_current_sector = info.get("sector", "")
_sector_benchmarks = SECTOR_BENCHMARKS.get(_current_sector, {})


def _render_metric_card(key: str, val: float | None) -> None:
    """Render a single metric card inside a bordered container."""
    cfg = METRIC_CONFIG.get(key, {})
    name = cfg.get("name", key)
    dot = _colour_dot(key, val)
    formatted = _format_val(key, val)

    with st.container(border=True):
        st.markdown(f"{dot} **{name}**" if dot else f"**{name}**", unsafe_allow_html=True)
        st.markdown(f"### {formatted}")

        # Sector benchmark indicator
        bench = _sector_benchmarks.get(key)
        if bench is not None:
            st.caption(f"Sector median: {_format_benchmark(key, bench)}")

        edu = EDUCATION.get(key)
        if edu:
            with st.popover("📚 Learn"):
                st.markdown(f"**Formula**\n\n{edu['formula']}")
                st.markdown(f"**Explanation**\n\n{edu['explanation']}")
                st.markdown(f"**Interpretation**\n\n{edu['interpretation']}")
                st.caption(edu["cfa_reading"])


def _render_category(title: str, metrics: dict[str, float | None]) -> None:
    """Render a full category section as an expander with a 3-column card grid."""
    with st.expander(title, expanded=True):
        keys = list(metrics.keys())
        for row_start in range(0, len(keys), 3):
            row_keys = keys[row_start : row_start + 3]
            cols = st.columns(3)
            for col, k in zip(cols, row_keys):
                with col:
                    _render_metric_card(k, metrics[k])


# ---------------------------------------------------------------------------
# Financial Metrics section
# ---------------------------------------------------------------------------
st.markdown('<div class="section-header"><h2>Financial Metrics</h2></div>', unsafe_allow_html=True)

valuation = compute_valuation_metrics(info)
profitability = compute_profitability_metrics(info)
financial_health = compute_financial_health_metrics(info)
cash_flow = compute_cash_flow_metrics(info)

_render_category("Valuation", valuation)
_render_category("Profitability", profitability)
_render_category("Financial Health", financial_health)
_render_category("Cash Flow", cash_flow)

# ---------------------------------------------------------------------------
# Charts section
# ---------------------------------------------------------------------------
st.divider()
st.markdown('<div class="section-header"><h2>Charts</h2></div>', unsafe_allow_html=True)

# Fetch chart data
price_df = get_price_history(ticker_input)
financials = get_financials(ticker_input)
income_stmt = financials.get("income_stmt")
cash_flow_stmt = financials.get("cash_flow")

# 1. Price & Volume — full width
with st.popover("📚 Learn"):
    st.markdown("**What this chart shows**")
    st.write(
        "12 months of daily price action shown as candlesticks (green = price "
        "rose that day, red = fell) with trading volume below."
    )
    st.markdown("**How to read it**")
    st.write(
        "Look for the overall trend direction, and whether major price moves "
        "happened on high or low volume. A strong move on high volume signals "
        "conviction — buyers or sellers are committed. A move on low volume is "
        "less reliable."
    )
    st.markdown("**CFA connection**")
    st.write(
        "Price and volume analysis underpins market efficiency theory. In a "
        "semi-strong efficient market (Book 3, Reading 43), past price data "
        "should already be reflected in current prices — which is why fundamental "
        "analysis (the rest of this dashboard) matters more than chart patterns alone."
    )

if price_df is not None:
    st.plotly_chart(price_chart(price_df), use_container_width=True)
    st.caption(
        "Look for price trends and volume spikes — rising price on high volume "
        "confirms buying conviction, while drops on heavy volume signal distribution."
    )
else:
    st.info("Price history is not available for this ticker.")

# 2. Revenue vs Net Income & EPS Trend — side by side
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    with st.popover("📚 Learn"):
        st.markdown("**What this chart shows**")
        st.write(
            "Quarterly revenue (blue) and net income (green) for the last 4 "
            "reported quarters."
        )
        st.markdown("**How to read it**")
        st.write(
            "The gap between revenue and net income bars is the cost structure "
            "of the business. A narrowing gap over time means margins are "
            "expanding — the company is becoming more profitable per pound of "
            "revenue. A widening gap means costs are growing faster than revenue."
        )
        st.markdown("**CFA connection**")
        st.write(
            "Revenue recognition and expense matching are covered in Book 3, "
            "Reading 30. The income statement is the starting point for all "
            "profitability metrics in this dashboard — gross margin, operating "
            "margin, net margin, and EPS all flow from it."
        )

    if income_stmt is not None:
        rev_fig = revenue_income_chart(income_stmt)
        if rev_fig is not None:
            st.plotly_chart(rev_fig, use_container_width=True)
            st.caption(
                "Compare revenue growth to net income growth — if income grows "
                "faster than revenue, margins are expanding."
            )
        else:
            st.info("Revenue and income data is not available for this ticker.")
    else:
        st.info("Quarterly income statement is not available for this ticker.")

with chart_col2:
    with st.popover("📚 Learn"):
        st.markdown("**What this chart shows**")
        st.write(
            "Basic earnings per share (EPS) for the last 4 quarters. "
            "EPS = Net Income / Shares Outstanding."
        )
        st.markdown("**How to read it**")
        st.write(
            "A rising EPS trend is one of the most reliable signals of a "
            "growing, healthy business. Watch for the slope — steep upward "
            "trends justify higher P/E and PEG ratios. Points below the dashed "
            "zero line mean the company lost money that quarter."
        )
        st.markdown("**CFA connection**")
        st.write(
            "EPS is the denominator in the P/E and PEG ratios shown in the "
            "Valuation section above. Book 3, Reading 30 covers EPS calculation "
            "in detail, including the difference between basic and diluted EPS "
            "and why diluted EPS is more conservative."
        )

    if income_stmt is not None:
        eps_fig = eps_trend_chart(income_stmt)
        if eps_fig is not None:
            st.plotly_chart(eps_fig, use_container_width=True)
            st.caption(
                "A rising EPS trend shows the company is earning more per share "
                "over time — the single most important driver of long-term stock price."
            )
        else:
            st.info("EPS data is not available for this ticker.")
    else:
        st.info("Quarterly income statement is not available for this ticker.")

# 3. FCF vs Net Income — full width
with st.popover("📚 Learn"):
    st.markdown("**What this chart shows**")
    st.write(
        "Free cash flow (green) versus net income (blue) for the last 4 "
        "quarters. FCF = Operating Cash Flow − Capital Expenditure."
    )
    st.markdown("**How to read it**")
    st.write(
        "When FCF bars are taller than net income bars, the company is "
        "generating more cash than its reported profit — a sign of high "
        "earnings quality. When FCF consistently falls below net income, "
        "reported profits are being propped up by accruals that haven't yet "
        "converted to cash. This is the visual version of the FCF Conversion "
        "metric in the dashboard."
    )
    st.markdown("**CFA connection**")
    st.write(
        "Cash flow analysis is covered in Book 3, Readings 32 and 33. The "
        "CFA curriculum emphasises that cash flow statements are harder to "
        "manipulate than income statements, making FCF a more reliable "
        "indicator of financial health than net income alone."
    )

if income_stmt is not None and cash_flow_stmt is not None:
    fcf_fig = fcf_vs_income_chart(income_stmt, cash_flow_stmt)
    if fcf_fig is not None:
        st.plotly_chart(fcf_fig, use_container_width=True)
        st.caption(
            "When free cash flow consistently tracks or exceeds net income, "
            "earnings quality is high — the company turns reported profits into real cash."
        )
    else:
        st.info("Free cash flow and income data is not available for this ticker.")
else:
    st.info("Quarterly financial statements are not available for this ticker.")

# ---------------------------------------------------------------------------
# Peer Comparison section
# ---------------------------------------------------------------------------
st.divider()
st.markdown('<div class="section-header"><h2>Peer Comparison</h2></div>', unsafe_allow_html=True)

peer_input = st.text_input(
    "Enter peer tickers separated by commas",
    placeholder="e.g. MSFT, GOOG, META",
    key="peer_input",
).strip().upper()

# Metrics where lower is better (for best/worst highlighting)
_LOWER_IS_BETTER = {
    "pe_ratio", "peg_ratio", "ev_ebitda", "pb_ratio", "ps_ratio",
    "debt_to_equity", "net_debt_ebitda", "capex_to_revenue",
}

# Ordered list of (category_label, metric_keys) for the comparison table
_CATEGORY_ROWS: list[tuple[str, list[str]]] = [
    ("Valuation", ["pe_ratio", "peg_ratio", "ev_ebitda", "pb_ratio", "ps_ratio", "dividend_yield"]),
    ("Profitability", ["gross_margin", "operating_margin", "net_margin", "roe", "roa", "roic"]),
    ("Financial Health", ["debt_to_equity", "current_ratio", "interest_coverage", "net_debt_ebitda"]),
    ("Cash Flow", ["fcf_yield", "fcf_conversion", "capex_to_revenue"]),
]

if st.button("Compare", disabled=not peer_input):
    peer_tickers = [t.strip() for t in peer_input.split(",") if t.strip()]
    all_tickers = [ticker_input] + [t for t in peer_tickers if t != ticker_input]

    with st.spinner("Fetching peer data…"):
        peer_data: dict[str, dict[str, float | None]] = {}
        for t in all_tickers:
            t_info = get_company_info(t)
            if t_info is not None:
                peer_data[t] = compute_all_metrics(t_info)
            else:
                peer_data[t] = {k: None for k in compute_all_metrics(info)}

    if peer_data:
        # Deduplicate column names (if the same ticker was entered twice)
        seen_cols: dict[str, int] = {}
        deduped_tickers: list[str] = []
        for t in all_tickers:
            if t in seen_cols:
                seen_cols[t] += 1
                deduped_tickers.append(f"{t}_{seen_cols[t]}")
            else:
                seen_cols[t] = 0
                deduped_tickers.append(t)

        # Build display rows with unique index labels
        rows: list[dict[str, str]] = []
        metric_keys_in_order: list[str] = []

        for cat_idx, (cat_label, keys) in enumerate(_CATEGORY_ROWS):
            # Category separator row with unique label
            sep = {"Metric": f"───── {cat_label} ─────"}
            for t in deduped_tickers:
                sep[t] = ""
            rows.append(sep)
            metric_keys_in_order.append("")

            for k in keys:
                cfg = METRIC_CONFIG.get(k, {})
                row: dict[str, str] = {"Metric": cfg.get("name", k)}
                for dt, t in zip(deduped_tickers, all_tickers):
                    row[dt] = _format_val(k, peer_data[t].get(k))
                rows.append(row)
                metric_keys_in_order.append(k)

        df_peer = pd.DataFrame(rows)

        # Use Metric column as index; append row number to guarantee uniqueness
        unique_labels = [
            f"{label} " if i > 0 and label in df_peer["Metric"].values[:i] else label
            for i, label in enumerate(df_peer["Metric"])
        ]
        df_peer["Metric"] = unique_labels
        df_peer = df_peer.set_index("Metric")

        # Styling: highlight best/worst per row
        def _highlight_row(row: pd.Series, metric_key: str) -> list[str]:
            """Return CSS styles for a single row."""
            styles = [""] * len(row)
            if not metric_key:
                return styles

            # Parse numeric values
            nums: dict[int, float] = {}
            for idx, val_str in enumerate(row):
                if val_str and val_str != "N/A":
                    try:
                        cleaned = val_str.replace("x", "").replace("%", "").strip()
                        nums[idx] = float(cleaned)
                    except ValueError:
                        pass

            if len(nums) < 2:
                return styles

            lower_better = metric_key in _LOWER_IS_BETTER
            best_idx = min(nums, key=nums.get) if lower_better else max(nums, key=nums.get)  # type: ignore[arg-type]
            worst_idx = max(nums, key=nums.get) if lower_better else min(nums, key=nums.get)  # type: ignore[arg-type]

            if best_idx != worst_idx:
                styles[best_idx] = "background-color: rgba(46, 160, 67, 0.15)"
                styles[worst_idx] = "background-color: rgba(218, 54, 51, 0.15)"

            return styles

        styled = df_peer.style
        for row_idx, m_key in enumerate(metric_keys_in_order):
            styled = styled.apply(
                lambda row, mk=m_key: _highlight_row(row, mk),
                axis=1,
                subset=pd.IndexSlice[df_peer.index[row_idx], :],
            )

        # Store comparison DataFrame in session state for CSV export
        st.session_state["comparison_df"] = df_peer

        st.dataframe(styled, use_container_width=True, height=700)

# ---------------------------------------------------------------------------
# CSV Export
# ---------------------------------------------------------------------------
st.divider()
st.markdown('<div class="section-header"><h2>Export</h2></div>', unsafe_allow_html=True)

comparison_df = st.session_state.get("comparison_df", None)

if comparison_df is not None and len(comparison_df.columns) > 0:
    # Export the full comparison table
    csv_string = comparison_df.to_csv()
    col_names = [c for c in comparison_df.columns]
    filename = "comparison_" + "_".join(col_names) + ".csv"
    label = f"Download comparison ({', '.join(col_names)}) as CSV"
else:
    # Single-ticker export
    all_metrics = compute_all_metrics(info)
    csv_rows: list[dict[str, str]] = []
    for key, val in all_metrics.items():
        cfg = METRIC_CONFIG.get(key, {})
        csv_rows.append({
            "Metric": cfg.get("name", key),
            ticker_input: _format_val(key, val),
        })
    csv_df = pd.DataFrame(csv_rows)
    csv_string = csv_df.to_csv(index=False)
    filename = f"{ticker_input}_metrics.csv"
    label = f"Download {ticker_input} metrics as CSV"

st.download_button(
    label=label,
    data=csv_string,
    file_name=filename,
    mime="text/csv",
)
