"""Inspect original As-Reported lines, 19 Headline Totals, and Official Regulatory Filings."""
import os
import sys
from merlin_alpha import MerlinClient


def main() -> None:
    symbol = sys.argv[1] if len(sys.argv) > 1 else "ASML"
    client = MerlinClient()
    if os.environ.get("MERLIN_KEY"):
        fin = client.company_financials(symbol)
        filings = client.company_filings(symbol).get("filings", [])
    else:
        bundle = client.public_company(symbol)
        fin = bundle["company"]
        filings = bundle.get("filings", [])

    print(f"=== {fin.get('name', symbol)} ({fin.get('symbol', symbol)}) | {fin.get('country', '')} | {fin.get('currency', '')} ===")
    print("\nExtracted Headline Totals (Annual):")
    for row in (fin.get("annual") or [])[:4]:
        print(f"  FY{row.get('fy')}: Revenue={row.get('revenue')} | NetIncome={row.get('netIncome')} | OCF={row.get('ocf')}")

    as_rep = fin.get("asReported") or []
    if as_rep:
        print("\nAs-Reported Financial Lines (Original as Filed — sample):")
        for line in as_rep[:6]:
            print(f"  [{line.get('statement', '')}] {line.get('label', '')} ({line.get('tag', '')})")

    if filings:
        print("\nOfficial Regulatory Filings:")
        for f in filings[:5]:
            print(f"  {f.get('form')} {f.get('period')} ({f.get('filed')}): {f.get('url')}")


if __name__ == "__main__":
    main()
