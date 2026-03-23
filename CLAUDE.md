# CFA Stock Analysis Dashboard

A Streamlit app that fetches stock data via yfinance and displays CFA-relevant financial metrics with an educational component — each metric shows its formula, plain-English explanation, and the Kaplan SchweserNotes reading it comes from.

## Tech stack

- Python 3.x
- Streamlit — UI framework
- yfinance — market data and fundamentals
- Plotly — interactive charts
- Pandas — data manipulation

## Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py

# Run on a specific port
streamlit run app.py --server.port 8502
```

## Project structure

```
CFA_Investing_dashboard/
├── .streamlit/
│   └── config.toml  # Streamlit theme (gold accent, dark background)
├── app.py           # Streamlit entry point, UI layout, and CSS injection
├── data.py          # yfinance fetching and caching
├── metrics.py       # All CFA ratio calculations
├── education.py     # Metric definitions: formula, explanation, CFA reading ref
├── charts.py        # Plotly chart builder functions
├── watchlist.json   # Persisted user watchlist (auto-generated)
├── requirements.txt
└── CLAUDE.md
```

## Architecture

- `app.py` imports from all other modules — it is the only file that calls Streamlit
- `data.py` returns raw dicts/DataFrames; it never calculates metrics
- `metrics.py` takes a raw data dict and returns a clean metrics dict; no Streamlit or API calls
- `education.py` exports a single dict `EDUCATION` keyed by metric name
- `charts.py` takes DataFrames and returns Plotly figures; no Streamlit calls except `st.plotly_chart`

## Coding conventions

- Use `@st.cache_data(ttl=3600)` on every yfinance fetch in `data.py`
- Always handle missing yfinance fields — return `None` and display "N/A" in the UI, never let the app crash
- Type hints on all functions
- Docstrings on all functions in `metrics.py` and `data.py`
- Metric keys must be consistent across `metrics.py` and `education.py` (same string keys)

## Education component

Each entry in the `EDUCATION` dict must have these fields:
- `formula` — the mathematical formula as a string
- `explanation` — one or two plain-English sentences
- `interpretation` — what a high or low value signals to an investor
- `cfa_reading` — e.g. "Book 3, Reading 48"

## Metric categories

Metrics are grouped into four categories used in the UI layout:
1. **Valuation** — P/E, PEG, EV/EBITDA, P/B, P/S, dividend yield
2. **Profitability** — gross margin, operating margin, net margin, ROE, ROA, ROIC
3. **Financial health** — debt/equity, current ratio, interest coverage, net debt/EBITDA
4. **Cash flow** — FCF yield, FCF conversion, capex/revenue

## File boundaries

- Safe to edit: `app.py`, `data.py`, `metrics.py`, `education.py`, `charts.py`, `requirements.txt`, `.streamlit/config.toml`
- Do not touch: `venv/`, `__pycache__/`
- Auto-generated: `watchlist.json` (user watchlist, persisted by app)

## Design system

The app uses a "Refined Dark Terminal" theme. Custom CSS is injected via `st.markdown(unsafe_allow_html=True)` in `app.py` after `st.set_page_config()`.

**Design tokens** (keep consistent across `app.py` CSS and `charts.py` constants):
- Background: `#0D1117` (primary), `#161B22` (secondary/cards)
- Accent: `#D4A843` (gold — buttons, borders, dividers)
- Text: `#E6EDF3` (primary), `#8B949E` (muted)
- Indicators: `#2EA043` (green), `#D29922` (amber), `#DA3633` (red)
- Charts: `#58A6FF` (blue), `#2EA043` (green), `#DA3633` (red)

**Fonts** (loaded via Google Fonts in CSS):
- Headers: DM Serif Display (serif)
- Numbers/body: JetBrains Mono (monospace)

**Streamlit theme** is set in `.streamlit/config.toml` — this is the base layer; CSS injection overrides specifics.

## Gotchas

- Streamlit CSS selectors (`data-testid="..."`) may change between Streamlit versions — test after upgrading
- Google Fonts in CSS `@import` requires internet; falls back to monospace offline
- `charts.py` font reference (`JetBrains Mono`) works because the font is loaded by the CSS in `app.py` — if CSS injection is removed, charts fall back to system monospace
- The metric colour-dot function returns raw HTML — any `st.markdown` rendering it must pass `unsafe_allow_html=True`
- `watchlist.json` is created on first save; the app handles the file not existing gracefully

## Status

All core features complete: search, metrics grid with education popovers, 4 chart types, peer comparison, watchlist, CSV export, custom dark theme with gold accents.
