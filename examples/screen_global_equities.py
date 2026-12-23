"""Screen global equities by audited revenue or ROIC (works with or without MERLIN_KEY)."""
import os
from merlin_alpha import MerlinClient


def main() -> None:
    client = MerlinClient()
    if os.environ.get("MERLIN_KEY"):
        res = client.screener(sort="roic_pct", limit=10)
    else:
        res = client.public_screener(sort="roic_pct", limit=10)

    print(f"{'Ticker':<10} {'Country':<8} {'Model':<10} {'Revenue (USD)':>16} {'ROIC %':>8}")
    print("-" * 58)
    for r in res.get("rows", []):
        rev = r.get("revenueUsd")
        roic = r.get("roicPct")
        rev_s = f"${rev / 1e9:,.2f}B" if rev is not None else "—"
        roic_s = f"{roic:.1f}%" if roic is not None else "—"
        print(f"{r.get('symbol', ''):<10} {r.get('country', ''):<8} {r.get('businessModel', ''):<10} {rev_s:>16} {roic_s:>8}")


if __name__ == "__main__":
    main()
