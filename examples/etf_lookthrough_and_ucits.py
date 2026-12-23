"""Screen European UCITS ETFs and active US mutual fund closet indexers."""
import os
from merlin_alpha import MerlinClient


def main() -> None:
    client = MerlinClient()
    if os.environ.get("MERLIN_KEY"):
        funds = client.funds(domicile="IE", vehicle="UCITS", limit=10)
    else:
        funds = client.public_funds(domicile="IE", limit=10)

    print("Irish UCITS ETFs:")
    for f in funds.get("rows", [])[:10]:
        aum = f.get("aum_usd")
        aum_s = f"${aum / 1e9:,.1f}B" if aum else "—"
        print(f"  {f.get('fund_id', ''):<10} {f.get('name', ''):<40} {aum_s:>10}  TER: {f.get('ter_bps', '—')} bps")


if __name__ == "__main__":
    main()
