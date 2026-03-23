"""CFA education data — formula, explanation, interpretation, and reading reference.

Each key must match the corresponding key in metrics.py.
"""

from __future__ import annotations

EDUCATION: dict[str, dict[str, str]] = {
    "pe_ratio": {
        "formula": "P/E = Price per Share / Earnings per Share (EPS)",
        "explanation": "The P/E ratio tells you how much investors are paying for each unit of earnings. A P/E of 25 means the market pays £25 for every £1 of annual profit the company generates.",
        "interpretation": "A high P/E suggests the market expects strong future growth — or that the stock is overvalued. A low P/E may signal undervaluation or a business in decline. Always compare against sector peers, never in isolation.",
        "cfa_reading": "Book 3, Reading 48",
    },
    "peg_ratio": {
        "formula": "PEG = P/E Ratio / Annual EPS Growth Rate (%)",
        "explanation": "PEG adjusts the P/E for growth, solving the problem that a high-growth company deserves a higher P/E. It was popularised by Peter Lynch as a quick sanity check on whether you're overpaying for growth.",
        "interpretation": "A PEG below 1.0 is often considered undervalued relative to its growth rate. Above 2.0 suggests the growth is already fully priced in. Like P/E, it is most useful when comparing companies within the same sector.",
        "cfa_reading": "Book 3, Reading 48",
    },
    "ev_ebitda": {
        "formula": "EV/EBITDA = (Market Cap + Total Debt − Cash) / EBITDA",
        "explanation": "EV/EBITDA values the entire business — debt included — relative to its operating earnings before accounting and financing decisions. It is capital-structure neutral, making it the preferred multiple for comparing companies with different levels of debt.",
        "interpretation": "Lower values suggest cheaper valuation. Highly capital-intensive sectors (energy, utilities) typically trade at lower multiples than asset-light businesses (software). A useful rule of thumb: below 10x is considered cheap in most sectors, though tech often trades at 20x+.",
        "cfa_reading": "Book 3, Reading 48",
    },
    "pb_ratio": {
        "formula": "P/B = Price per Share / Book Value per Share",
        "explanation": "P/B compares the market's valuation to the accounting value of the company's net assets. It anchors the valuation to what shareholders would theoretically receive if the company were liquidated today.",
        "interpretation": "A P/B below 1.0 means the market values the company below its book value — often a signal of distress or poor returns on equity. High P/B is common in asset-light businesses where intangibles (brand, software) are not fully captured on the balance sheet. Best used for banks and capital-heavy industries.",
        "cfa_reading": "Book 3, Reading 48",
    },
    "ps_ratio": {
        "formula": "P/S = Market Capitalisation / Total Revenue",
        "explanation": "P/S values the company relative to its top-line revenue rather than profits. It is particularly useful when earnings are negative or volatile — which is common for high-growth companies reinvesting heavily, like Palantir or Credo Technology.",
        "interpretation": "A lower P/S suggests cheaper valuation, but profitability matters too — a low P/S on a business with structurally thin margins is not automatically attractive. High P/S (10x+) is only justified if the business has a credible path to strong margins at scale.",
        "cfa_reading": "Book 3, Reading 48",
    },
    "dividend_yield": {
        "formula": "Dividend Yield = Annual Dividends per Share / Price per Share",
        "explanation": "Dividend yield measures the income return you receive from holding a stock, expressed as a percentage of its price. Together with capital gains, it forms the total return an investor earns: Total Return = Dividend Yield + Capital Gain.",
        "interpretation": "A higher yield provides more current income but may signal a maturing business with limited reinvestment opportunities. Yields that are unusually high (above 6–8%) can indicate the market expects a dividend cut. Growth companies like Nvidia typically pay little or no dividend, reinvesting cash instead.",
        "cfa_reading": "Book 3, Reading 49",
    },
    "gross_margin": {
        "formula": "Gross Margin = (Revenue − Cost of Goods Sold) / Revenue",
        "explanation": "Gross margin captures how much revenue remains after the direct costs of producing goods or services. It is the first and purest measure of a company's pricing power and production efficiency, before any overhead, R&D, or administrative costs are deducted.",
        "interpretation": "Software companies often exceed 70% gross margin because their marginal cost of serving an extra customer is near zero. Manufacturers and retailers operate at 20–40%. A rising gross margin over time is a strong signal of improving competitive position or pricing power.",
        "cfa_reading": "Book 3, Reading 30",
    },
    "operating_margin": {
        "formula": "Operating Margin = EBIT / Revenue",
        "explanation": "Operating margin measures profitability after all operating costs — including R&D, sales, and administration — but before interest and taxes. It reflects how efficiently management runs the core business, independent of how the company is financed.",
        "interpretation": "Operating margin is more meaningful than gross margin for comparing companies across industries, because it captures the full cost structure. A company with a widening operating margin is either growing revenue faster than costs, or cutting costs without sacrificing revenue — both are positive signals.",
        "cfa_reading": "Book 3, Reading 30",
    },
    "net_margin": {
        "formula": "Net Margin = Net Income / Revenue",
        "explanation": "Net margin is the bottom line — what fraction of each pound of revenue actually becomes profit for shareholders after all costs, interest, and taxes. It is the most complete measure of profitability but also the most susceptible to one-off items and accounting choices.",
        "interpretation": "Net margin varies enormously by industry: grocery retailers operate below 3%, while software businesses can exceed 30%. The trend matters more than the absolute level — a net margin expanding year-on-year signals improving profitability, while a contracting margin warrants investigation.",
        "cfa_reading": "Book 3, Reading 30",
    },
    "roe": {
        "formula": "ROE = Net Income / Shareholders' Equity",
        "explanation": "ROE measures how much profit the company generates for every pound of equity shareholders have invested. The DuPont framework decomposes ROE into three drivers: net margin (profitability) × asset turnover (efficiency) × financial leverage — making it a powerful diagnostic tool.",
        "interpretation": "An ROE consistently above 15% is generally considered strong. However, ROE can be inflated by high leverage — a company borrowing heavily to buy back shares mechanically raises ROE without improving the underlying business. Always cross-check with ROA to distinguish genuine efficiency from financial engineering.",
        "cfa_reading": "Book 3, Reading 35",
    },
    "roa": {
        "formula": "ROA = Net Income / Total Assets",
        "explanation": "ROA measures how efficiently a company uses its entire asset base — debt-financed and equity-financed — to generate profit. Unlike ROE, it is not affected by leverage, making it a cleaner measure of operational efficiency.",
        "interpretation": "ROA above 5% is typically considered healthy, though capital-intensive industries (utilities, airlines) naturally have lower ROA than asset-light businesses (software, consulting). When ROA is significantly lower than ROE, the company is using substantial debt to boost returns — which amplifies both gains and losses.",
        "cfa_reading": "Book 3, Reading 35",
    },
    "roic": {
        "formula": "ROIC ≈ Net Income / (Total Equity + Total Debt)",
        "explanation": "ROIC measures the return generated on all capital invested in the business — both equity and debt. It is the most rigorous measure of capital allocation quality. When ROIC exceeds the company's cost of capital (WACC), the business is creating value; when it falls below, it is destroying it.",
        "interpretation": "Sustained ROIC above 15% is a hallmark of high-quality businesses with durable competitive advantages. The comparison that matters most is ROIC vs WACC — a company with 12% ROIC and 8% WACC is creating value, while one with 12% ROIC and 14% WACC is not. Note: this dashboard approximates ROIC using net income rather than NOPAT.",
        "cfa_reading": "Book 2, Reading 26",
    },
    "debt_to_equity": {
        "formula": "Debt/Equity = Total Debt / Shareholders' Equity",
        "explanation": "Debt/equity measures financial leverage — how much of the company's assets are financed by debt relative to equity. It directly captures the capital structure decisions discussed in the Corporate Issuers section of the CFA curriculum.",
        "interpretation": "A ratio above 2.0 is generally considered high, though capital-intensive industries (utilities, real estate) routinely operate at higher leverage. High D/E amplifies both returns in good times and losses in bad times — the same mechanism as using margin in investing. Rising D/E over time is worth monitoring closely.",
        "cfa_reading": "Book 3, Reading 35",
    },
    "current_ratio": {
        "formula": "Current Ratio = Current Assets / Current Liabilities",
        "explanation": "The current ratio measures short-term liquidity — whether the company has enough assets it can convert to cash within a year to cover its obligations due within a year. It is the core metric in the working capital and liquidity reading of the CFA curriculum.",
        "interpretation": "A ratio above 1.5 is generally healthy. Below 1.0 means the company technically owes more in the short term than it can readily pay — a potential liquidity warning. However, some businesses (large retailers, subscription SaaS) intentionally run low current ratios because they collect cash before paying suppliers.",
        "cfa_reading": "Book 2, Reading 25",
    },
    "interest_coverage": {
        "formula": "Interest Coverage = EBIT / Interest Expense",
        "explanation": "Interest coverage measures how comfortably a company can service its debt from operating earnings. It answers: if profits stayed flat, how many times over could the company pay its annual interest bill? yfinance does not reliably expose interest expense data, so this metric is not available in the dashboard.",
        "interpretation": "A ratio below 2.0 is considered a warning sign — the company has limited buffer if earnings decline. Below 1.0 means operating profit does not cover interest, which is unsustainable without asset sales or new financing. Investment-grade companies typically maintain coverage above 3.0x.",
        "cfa_reading": "Book 3, Reading 35",
    },
    "net_debt_ebitda": {
        "formula": "Net Debt/EBITDA = (Total Debt − Cash) / EBITDA",
        "explanation": "Net debt/EBITDA expresses leverage in terms of how many years of operating profit it would take to repay all net debt. It is the standard leverage metric used by credit analysts and is central to understanding a company's debt sustainability.",
        "interpretation": "Below 2.0x is generally conservative. Between 2.0–4.0x is moderate leverage, common in stable industrial businesses. Above 4.0x raises concerns about refinancing risk, particularly in a rising interest rate environment. Negative values mean the company holds more cash than debt — a net cash position.",
        "cfa_reading": "Book 3, Reading 35",
    },
    "fcf_yield": {
        "formula": "FCF Yield = Free Cash Flow / Market Capitalisation",
        "explanation": "FCF yield is the cash-flow equivalent of earnings yield (the inverse of P/E). It measures how much free cash the business generates relative to what you pay for it as a shareholder. Many professional investors prefer it to earnings-based metrics because free cash flow is harder to manipulate than reported earnings.",
        "interpretation": "An FCF yield above 5% is generally considered attractive. It represents the theoretical maximum a company could return to shareholders through dividends and buybacks while maintaining its current operations. A rising FCF yield over time — driven by growing cash flow rather than a falling price — is a strong positive signal.",
        "cfa_reading": "Book 3, Reading 33",
    },
    "fcf_conversion": {
        "formula": "FCF Conversion = Free Cash Flow / Net Income",
        "explanation": "FCF conversion measures earnings quality — how much of the profit reported on the income statement actually materialises as cash in the bank. It exposes the gap between accounting profit (which includes non-cash items and accruals) and real cash generation.",
        "interpretation": "A ratio above 100% means the company generates more cash than its reported profit — typically a sign of high earnings quality and conservative accounting. Below 80% suggests earnings are being supported by accruals that may not convert to cash. Persistently low FCF conversion is a common warning sign in forensic accounting.",
        "cfa_reading": "Book 3, Reading 33",
    },
    "capex_to_revenue": {
        "formula": "Capex/Revenue = Capital Expenditure / Revenue",
        "explanation": "Capex/revenue measures how capital-intensive the business is — what fraction of every pound of revenue must be reinvested in physical assets to maintain and grow the business. Capex is approximated here as the difference between operating cash flow and free cash flow.",
        "interpretation": "Asset-light businesses (software, marketplaces) typically have capex/revenue below 5%, leaving the majority of cash flow available for shareholders. Capital-intensive businesses (semiconductors, energy, telecoms) often reinvest 15–30% of revenue. High capex is not inherently bad — it can drive future growth — but it directly reduces the free cash flow available today.",
        "cfa_reading": "Book 2, Reading 26",
    },
}
