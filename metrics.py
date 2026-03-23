"""CFA ratio calculations.

Takes raw data dicts and returns clean metrics dicts.
No Streamlit or API calls.
"""

from __future__ import annotations

from typing import Any


def _safe_div(numerator: float | None, denominator: float | None) -> float | None:
    """Return numerator / denominator, or None if either is missing or denominator is zero."""
    if numerator is None or denominator is None:
        return None
    try:
        if denominator == 0:
            return None
        return numerator / denominator
    except (TypeError, ZeroDivisionError):
        return None


def _get_float(info: dict[str, Any], key: str) -> float | None:
    """Safely extract a numeric value from the info dict."""
    val = info.get(key)
    if isinstance(val, (int, float)):
        return float(val)
    return None


def compute_valuation_metrics(info: dict[str, Any]) -> dict[str, float | None]:
    """Compute valuation ratios from yfinance info dict.

    Returns dict with keys: pe_ratio, peg_ratio, ev_ebitda, pb_ratio,
    ps_ratio, dividend_yield. Values are None when data is unavailable.
    """
    return {
        "pe_ratio": _get_float(info, "trailingPE"),
        "peg_ratio": _get_float(info, "trailingPegRatio"),
        "ev_ebitda": _get_float(info, "enterpriseToEbitda"),
        "pb_ratio": _get_float(info, "priceToBook"),
        "ps_ratio": _get_float(info, "priceToSalesTrailing12Months"),
        # yfinance returns dividendYield in percent form (e.g. 0.42 = 0.42%)
        # Convert to 0-1 decimal to match other percentage metrics
        "dividend_yield": _safe_div(_get_float(info, "dividendYield"), 100),
    }


def compute_profitability_metrics(info: dict[str, Any]) -> dict[str, float | None]:
    """Compute profitability ratios from yfinance info dict.

    Returns dict with keys: gross_margin, operating_margin, net_margin,
    roe, roa, roic. Margin/return values are 0-1 decimals.
    """
    # ROIC approximation: net income / (total debt + market cap - cash)
    net_income = _get_float(info, "netIncomeToCommon")
    total_debt = _get_float(info, "totalDebt")
    market_cap = _get_float(info, "marketCap")
    total_cash = _get_float(info, "totalCash")

    roic = None
    if net_income is not None and total_debt is not None and market_cap is not None and total_cash is not None:
        invested_capital = total_debt + market_cap - total_cash
        roic = _safe_div(net_income, invested_capital)

    return {
        "gross_margin": _get_float(info, "grossMargins"),
        "operating_margin": _get_float(info, "operatingMargins"),
        "net_margin": _get_float(info, "profitMargins"),
        "roe": _get_float(info, "returnOnEquity"),
        "roa": _get_float(info, "returnOnAssets"),
        "roic": roic,
    }


def compute_financial_health_metrics(info: dict[str, Any]) -> dict[str, float | None]:
    """Compute financial-health ratios from yfinance info dict.

    Returns dict with keys: debt_to_equity, current_ratio,
    interest_coverage, net_debt_ebitda.
    """
    # debtToEquity from yfinance is already percentage (e.g. 102.63 means 1.0263x)
    raw_de = _get_float(info, "debtToEquity")
    debt_to_equity = raw_de / 100.0 if raw_de is not None else None

    # Interest coverage: EBITDA / interest expense (if available)
    ebitda = _get_float(info, "ebitda")
    interest_expense = _get_float(info, "interestExpense")
    interest_coverage = None
    if ebitda is not None and interest_expense is not None and interest_expense != 0:
        # interestExpense from yfinance is typically negative, take abs
        interest_coverage = _safe_div(ebitda, abs(interest_expense))

    # Net debt / EBITDA
    total_debt = _get_float(info, "totalDebt")
    total_cash = _get_float(info, "totalCash")
    net_debt_ebitda = None
    if total_debt is not None and total_cash is not None and ebitda is not None:
        net_debt = total_debt - total_cash
        net_debt_ebitda = _safe_div(net_debt, ebitda)

    return {
        "debt_to_equity": debt_to_equity,
        "current_ratio": _get_float(info, "currentRatio"),
        "interest_coverage": interest_coverage,
        "net_debt_ebitda": net_debt_ebitda,
    }


def compute_cash_flow_metrics(info: dict[str, Any]) -> dict[str, float | None]:
    """Compute cash-flow ratios from yfinance info dict.

    Returns dict with keys: fcf_yield, fcf_conversion, capex_to_revenue.
    """
    fcf = _get_float(info, "freeCashflow")
    market_cap = _get_float(info, "marketCap")
    net_income = _get_float(info, "netIncomeToCommon")
    ocf = _get_float(info, "operatingCashflow")
    revenue = _get_float(info, "totalRevenue")

    # Capex approximation: operating cash flow - free cash flow
    capex = None
    if ocf is not None and fcf is not None:
        capex = ocf - fcf

    return {
        "fcf_yield": _safe_div(fcf, market_cap),
        "fcf_conversion": _safe_div(fcf, net_income),
        "capex_to_revenue": _safe_div(capex, revenue),
    }


def compute_all_metrics(info: dict[str, Any]) -> dict[str, float | None]:
    """Compute all metrics and return a single flat dict.

    Convenience wrapper used by peer comparison and CSV export.
    """
    result: dict[str, float | None] = {}
    result.update(compute_valuation_metrics(info))
    result.update(compute_profitability_metrics(info))
    result.update(compute_financial_health_metrics(info))
    result.update(compute_cash_flow_metrics(info))
    return result


# ---------------------------------------------------------------------------
# Sector benchmarks — median values per sector
# ---------------------------------------------------------------------------
# Ratios stored as raw numbers; margins/yields as 0–1 decimals (same units
# as the compute functions output).

SECTOR_BENCHMARKS: dict[str, dict[str, float]] = {
    "Technology": {
        "pe_ratio": 28.0,
        "ev_ebitda": 20.0,
        "gross_margin": 0.55,
        "operating_margin": 0.22,
        "net_margin": 0.18,
        "roe": 0.25,
        "debt_to_equity": 0.60,
        "current_ratio": 2.0,
        "fcf_yield": 0.035,
    },
    "Energy": {
        "pe_ratio": 12.0,
        "ev_ebitda": 6.0,
        "gross_margin": 0.45,
        "operating_margin": 0.15,
        "net_margin": 0.10,
        "roe": 0.18,
        "debt_to_equity": 0.45,
        "current_ratio": 1.2,
        "fcf_yield": 0.07,
    },
    "Industrials": {
        "pe_ratio": 22.0,
        "ev_ebitda": 14.0,
        "gross_margin": 0.32,
        "operating_margin": 0.12,
        "net_margin": 0.08,
        "roe": 0.20,
        "debt_to_equity": 0.80,
        "current_ratio": 1.4,
        "fcf_yield": 0.04,
    },
    "Financial Services": {
        "pe_ratio": 14.0,
        "ev_ebitda": 10.0,
        "gross_margin": 0.60,
        "operating_margin": 0.30,
        "net_margin": 0.25,
        "roe": 0.12,
        "debt_to_equity": 1.50,
        "current_ratio": 1.1,
        "fcf_yield": 0.06,
    },
    "Healthcare": {
        "pe_ratio": 24.0,
        "ev_ebitda": 16.0,
        "gross_margin": 0.55,
        "operating_margin": 0.15,
        "net_margin": 0.10,
        "roe": 0.15,
        "debt_to_equity": 0.70,
        "current_ratio": 1.8,
        "fcf_yield": 0.04,
    },
    "Consumer Cyclical": {
        "pe_ratio": 20.0,
        "ev_ebitda": 12.0,
        "gross_margin": 0.35,
        "operating_margin": 0.10,
        "net_margin": 0.06,
        "roe": 0.18,
        "debt_to_equity": 0.90,
        "current_ratio": 1.3,
        "fcf_yield": 0.045,
    },
    "Communication Services": {
        "pe_ratio": 18.0,
        "ev_ebitda": 10.0,
        "gross_margin": 0.50,
        "operating_margin": 0.20,
        "net_margin": 0.15,
        "roe": 0.14,
        "debt_to_equity": 1.00,
        "current_ratio": 1.2,
        "fcf_yield": 0.05,
    },
    "Utilities": {
        "pe_ratio": 18.0,
        "ev_ebitda": 12.0,
        "gross_margin": 0.40,
        "operating_margin": 0.25,
        "net_margin": 0.12,
        "roe": 0.10,
        "debt_to_equity": 1.40,
        "current_ratio": 0.8,
        "fcf_yield": 0.04,
    },
}
