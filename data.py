"""Data fetching layer — all yfinance calls live here.

Returns raw dicts/DataFrames. Never calculates metrics.
"""

from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st
import yfinance as yf


@st.cache_data(ttl=3600)
def get_company_info(ticker: str) -> dict[str, Any] | None:
    """Fetch company profile and key stats from yfinance.

    Returns a flat dict with the fields used by the header card and
    metrics modules, or None if the ticker is invalid.
    """
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        if not info or info.get("regularMarketPrice") is None:
            return None
        return info
    except Exception:
        return None


@st.cache_data(ttl=3600)
def get_price_history(ticker: str, period: str = "1y") -> pd.DataFrame | None:
    """Fetch OHLCV price history.

    Returns a DataFrame with Date index and columns Open, High, Low,
    Close, Volume, or None on failure.
    """
    try:
        stock = yf.Ticker(ticker)
        df = stock.history(period=period)
        if df.empty:
            return None
        return df
    except Exception:
        return None


@st.cache_data(ttl=3600)
def get_financials(ticker: str) -> dict[str, pd.DataFrame | None]:
    """Fetch quarterly income statement and cash flow statement.

    Returns a dict with keys 'income_stmt' and 'cash_flow', each
    being a DataFrame (rows = line items, columns = quarter-end dates
    sorted newest-first) or None if unavailable.
    """
    result: dict[str, pd.DataFrame | None] = {
        "income_stmt": None,
        "cash_flow": None,
    }
    try:
        stock = yf.Ticker(ticker)
        inc = stock.quarterly_income_stmt
        if inc is not None and not inc.empty:
            result["income_stmt"] = inc
        cf = stock.quarterly_cash_flow
        if cf is not None and not cf.empty:
            result["cash_flow"] = cf
    except Exception:
        pass
    return result
