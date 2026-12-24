<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/merlin-banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/merlin-banner-light.svg">
  <img alt="Merlin Alpha — Financial statements, regulatory filings & ETF holdings for 38,000 stocks." src="./assets/merlin-banner-light.svg" width="100%">
</picture>

# Merlin Alpha — Python Client, MCP Config & Examples

**Financial statements, regulatory filings & ETF holdings for 38,000 stocks.** Deep company statements with context, KPIs, and quantitative data straight from 71 national regulators. Official zero-dependency Python client, Model Context Protocol (MCP) configuration, and runnable examples for **[Merlin Alpha](https://merlinalpha.com)**: original as-reported financial statements, 19 clean headline totals across **~38,000 global stocks**, **1,099,367 official filings** across 71 regulators, and **297,791 ETFs & global funds**.

[Public Explorer](https://merlinalpha.com/explore) · [Official Filings](https://merlinalpha.com/filings) · [ETFs & Funds](https://merlinalpha.com/funds) · [Documentation](https://merlinalpha.com/docs/) · [API Early Access](https://merlinalpha.com/#early-access) · [X (@MerlinAlphaHQ)](https://x.com/MerlinAlphaHQ)

---

## Core Data Architecture

| Layer | Scale | What's Included |
|---|---|---|
| **As-Reported Statements** | ~38,000 global stocks (80 countries) | Original Income Statement, Balance Sheet & Cash Flow tables straight from each company's 10-K or Annual Report — zero forced templates, zero double-counting, zero sign conflicts |
| **19 Headline Totals** | 8 IS · 6 BS · 5 CF | Clean comparable totals extracted straight from each company's as-reported statements for screening, multiples, charts & KPI cards (`gross_profit` stays `null` if not reported, e.g. banks) |
| **Official Regulatory Filings** | 1,099,367 filings · 71 regulators | SEC EDGAR, EU ESEF (25 countries), UK FCA NSM, Switzerland SIX, Japan EDINET, Korea OpenDART, Hong Kong HKEXnews, Taiwan MOPS, India NSE/BSE, Australia ASX, Canada SEDAR+, Brazil CVM |
| **ETFs & Global Funds** | 297,791 funds · 128 domiciles | Issuer-direct daily ETF holdings & net flows (5,617 ETFs mapped across 14,551 stocks), US SEC N-PORT/N-CEN 40-Act mutual funds, EU UCITS & closet-indexer overlap |

**19 Extracted Headline Totals:**
- **Income Statement (8):** `revenue`, `gross_profit` (`null` if unreported), `operating_income`, `pretax_income`, `net_income` (`net_income_parent`), `eps_basic`, `eps_diluted`, `weighted_shares_basic` / `diluted`
- **Balance Sheet (6):** `cash_and_equivalents` (+ short-term investments), `total_debt`, `total_assets`, `total_liabilities`, `total_equity` (`total_equity_parent`), `common_shares_outstanding`
- **Cash Flow (5):** `operating_cash_flow`, `capex` (→ FCF), `cf_da` (→ EBITDA), `dividends_paid`, `share_repurchases`

**Primary-Source Licensing Boundary:** All public Explorer, REST API v1, CSV/Parquet, and MCP endpoints deliver strictly Merlin-owned official regulatory filings and primary fund disclosures (zero licensed third-party exchange quotes).

---

## 30-Second Quickstart (No API Key Required)

Install directly from GitHub (zero third-party runtime dependencies, Python 3.10+ stdlib only):

```bash
pip install "git+https://github.com/merlinalpha/merlin-alpha.git"
```

Query audited public fundamentals, original as-reported statements, official filings, and formula-safe CSV exports immediately without an account:

```python
from merlin_alpha import MerlinClient

client = MerlinClient()

# 1. Screen audited European equities
nl = client.public_screener(country="NL", sort="revenue_usd")
for row in nl["rows"][:5]:
    print(row["symbol"], row["name"], row["revenueUsd"], row["roicPct"])

# 2. Inspect 19 headline totals, original as-reported lines & official filings
aapl = client.public_company("AAPL")
print("FY2025 revenue:", aapl["company"]["annual"][0]["revenue"])
print("As-reported rows:", len(aapl["company"].get("asReported", [])))
print("Latest SEC filing:", aapl["filings"][0]["url"])

# 3. Download formula-safe CSV directly
csv_text = client.public_company_csv("AAPL")
```

---

## Lakehouse REST API v1 (Early Access)

The Public Explorer and public JSON/CSV/Markdown routes are live free today. Full REST API v1 keys across ~38,000 stocks, hosted MCP, incremental `/changes` delta sync, and institutional Bulk Parquet are onboarding in waves — **[join the early-access waitlist](https://merlinalpha.com/#early-access)**.

```python
import os
from merlin_alpha import MerlinClient

client = MerlinClient(api_key=os.environ["MERLIN_KEY"])

# Full multi-year as-reported statements + 19 extracted headline totals
asml = client.company_financials("ASML")

# Official regulatory filings (AFM ESEF & SEC 20-F)
filings = client.company_filings("ASML")

# Screen European UCITS ETFs as formula-safe CSV
ucits_csv = client.funds(domicile="IE", vehicle="UCITS", fmt="csv")

# Incremental delta feed of recently filed issuers
deltas = client.changes(since="2026-12-22T00:00:00Z")
```

---

## Use Inside Claude, OpenAI, Excel, Google Sheets, Cursor & Python

Step-by-step setup guides live at **[merlinalpha.com/docs/integrations/](https://merlinalpha.com/docs/integrations/)**:

- **[Claude (Desktop & Code)](https://merlinalpha.com/docs/integrations/claude/)** — Streamable HTTP MCP server or instant `/stocks/<TICKER>.md` dossiers
- **[OpenAI & ChatGPT](https://merlinalpha.com/docs/integrations/openai/)** — Responses API MCP tool, Connectors & OpenAPI 3.1 Actions
- **[Microsoft Excel](https://merlinalpha.com/docs/integrations/excel/)** — Power Query (`Data → From Web`) on formula-safe `?format=csv`
- **[Google Sheets](https://merlinalpha.com/docs/integrations/google-sheets/)** — `=IMPORTDATA("https://merlinalpha.com/api/public/company/AAPL?format=csv")` & Apps Script
- **[Cursor IDE](https://merlinalpha.com/docs/integrations/cursor/)** — `.cursor/mcp.json` read-only financial schema tools
- **[Python, Pandas & DuckDB](https://merlinalpha.com/docs/integrations/python/)** — Zero-dependency client, CSV & presigned Bulk Parquet

### Claude Code CLI (1 command)

```bash
claude mcp add --transport http merlin-alpha https://app.merlinalpha.com/mcp \
  --header "Authorization: Bearer $MERLIN_KEY"
```

### Claude Desktop & Cursor (`mcp/claude_desktop_config.json`)

```json
{
  "mcpServers": {
    "merlin-alpha": {
      "url": "https://app.merlinalpha.com/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_MERLIN_KEY"
      }
    }
  }
}
```

### Core Read-Only MCP Tools

| Tool | Purpose |
|---|---|
| `lakehouse_screener` | Screen ~38,000 global stocks across 80 countries by the 19 headline totals, margins, ROIC, growth, or KPIs |
| `lakehouse_company_financials` | Original as-reported IS/BS/CF statements as filed, 19 headline totals, restatements & official filings |
| `lakehouse_company_intelligence` | Business/geographic segments, operating KPIs, debt schedules & click-to-filing citations |
| `lakehouse_company_ownership` | SEC 13F holders, Form 4 insiders, EU regulatory shorts & canonical LEI/ISIN/CIK graph |
| `lakehouse_global_funds` | Search 297,791 ETFs, UCITS & mutual funds with holdings, TER, flows & closet-indexer overlap |
| `lakehouse_status` | Release version, filing freshness & coverage counts |

---

## Runnable Examples

All examples run out of the box against public endpoints (no key needed) and automatically upgrade to the full Lakehouse v1 API when `MERLIN_KEY` is set:

```bash
python3 examples/screen_global_equities.py
python3 examples/inspect_standardized_vs_as_reported.py ASML
python3 examples/etf_lookthrough_and_ucits.py
```

---

## Machine-Readable Documentation

- OpenAPI 3.1 Spec: `https://app.merlinalpha.com/api/v1/lakehouse/openapi.json`
- Full Docs & Guides: `https://merlinalpha.com/docs/`
- Coding-Agent Compendium: `https://merlinalpha.com/llms.txt` & `https://merlinalpha.com/llms-full.txt`
- Per-Company Markdown Dossiers: `https://merlinalpha.com/stocks/AAPL.md` (replace `AAPL` with any ticker)

## License

MIT — see [LICENSE](LICENSE).
