# Merlin Alpha — Python Client, MCP Setup & Examples

Official open-source Python client, Model Context Protocol (MCP) configuration, and runnable examples for **[Merlin Alpha](https://merlinalpha.com)** — audited global equity financial statements (**Standardized + Verbatim As-Reported**), **Official Regulatory Filings** across 71 regulators in 80 countries, and **297,791 ETFs & Global Funds**.

[Public Explorer](https://merlinalpha.com/explore) · [Official Filings](https://merlinalpha.com/filings) · [ETFs & Funds](https://merlinalpha.com/funds) · [Documentation](https://merlinalpha.com/docs/) · [REST API Reference](https://merlinalpha.com/docs/api/) · [X (@MerlinAlphaHQ)](https://x.com/MerlinAlphaHQ)

---

## What Merlin Alpha Covers

- **Global Equities (Standardized + Verbatim As-Reported):** Rolling out **Global Top 5,000** equities first, expanding systematically to **21,000+** across 80 countries. Every company provides both **68 standardized lines across 5 accounting models** (Corporate, Bank, Insurance, REIT, Utility) and **100% verbatim issuer-printed as-reported lines** with US-GAAP / IFRS taxonomy tags.
- **Official Regulatory Filings:** 1,099,367 archived corporate filings across 71 official national regulators — US SEC EDGAR (10-K, 10-Q, 20-F), Pan-European ESEF (AMF, AFM, BaFin, FSMA, Consob, CNMV, Nordics), UK FCA NSM, Switzerland SIX, Japan FSA EDINET, South Korea FSS OpenDART, Hong Kong HKEXnews, Taiwan MOPS, India NSE/BSE, Australia ASX, Canada SEDAR+, and Brazil CVM.
- **ETFs & Global Funds:** 297,791 listed ETFs and non-listed funds across 128 domiciles — issuer-direct daily holdings & net flows (5,617 ETFs mapped across 14,551 stocks), US SEC N-PORT/N-CEN 40-Act mutual funds, European ESMA UCITS, and active mutual fund closet-indexer overlap.
- **Clean Licensing Boundary:** All public Explorer, REST API v1, CSV/Parquet, and MCP endpoints deliver strictly Merlin-owned official regulatory filings and primary fund disclosures (zero licensed third-party exchange quotes).

---

## 30-Second Quickstart (No API Key Required)

Install directly from GitHub (zero third-party runtime dependencies — Python 3.10+ stdlib only):

```bash
pip install "git+https://github.com/merlinalpha/merlin-alpha.git"
```

Query audited public fundamentals, verbatim as-reported statements, official filings, and CSV exports immediately without an account:

```python
from merlin_alpha import MerlinClient

client = MerlinClient()

# 1. Screen audited European equities
nl = client.public_screener(country="NL", sort="revenue_usd")
for row in nl["rows"][:5]:
    print(row["symbol"], row["name"], row["revenueUsd"], row["roicPct"])

# 2. Inspect BOTH Standardized and Verbatim As-Reported lines + Official Filings
aapl = client.public_company("AAPL")
print("Standardized FY2025 revenue:", aapl["company"]["annual"][0]["revenue"])
print("As-reported rows:", len(aapl["company"].get("asReported", [])))
print("Latest SEC filing:", aapl["filings"][0]["url"])

# 3. Download formula-safe CSV directly
csv_text = client.public_company_csv("AAPL")
```

---

## Authenticated Lakehouse REST API v1

Request an API key at **[app.merlinalpha.com](https://app.merlinalpha.com/)** to unlock full multi-year standardized & verbatim as-reported statements, 71-regulator filing catalogs, 297,791 global funds, incremental `/changes` delta sync, and institutional Bulk Parquet downloads.

```python
import os
from merlin_alpha import MerlinClient

client = MerlinClient(api_key=os.environ["MERLIN_KEY"])

# Full multi-year standardized + verbatim as-reported statements
asml = client.company_financials("ASML")

# Official regulatory filings (AFM ESEF & SEC 20-F)
filings = client.company_filings("ASML")

# Screen European UCITS ETFs as CSV
ucits_csv = client.funds(domicile="IE", vehicle="UCITS", fmt="csv")

# Incremental delta feed of recently filed issuers
deltas = client.changes(since="2026-12-22T00:00:00Z")
```

---

## Connect Claude, ChatGPT, or Cursor via MCP

Merlin Alpha hosts a native Streamable HTTP **Model Context Protocol (MCP)** server at `https://app.merlinalpha.com/mcp` exposing strictly read-only, idempotent financial data tools.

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
| `lakehouse_screener` | Screen global equities across 80 countries by standardized financials, margins, ROIC, growth, or KPIs |
| `lakehouse_company_financials` | Multi-year standardized statements (68 lines), verbatim as-reported rows, restatements & official filings |
| `lakehouse_company_intelligence` | Business/geographic segments, operating KPIs, debt schedules & click-to-filing citations |
| `lakehouse_company_ownership` | SEC 13F holders, Form 4 insiders, EU regulatory shorts & canonical LEI/ISIN/CIK graph |
| `lakehouse_global_funds` | Search 297,791 ETFs, UCITS & mutual funds with holdings, TER, flows & closet-indexer overlap |
| `lakehouse_status` | Release version, filing freshness & rollout counts |

---

## Runnable Examples

All examples work out of the box against public endpoints (no key needed) and automatically upgrade to the full Lakehouse v1 API when `MERLIN_KEY` is set:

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
