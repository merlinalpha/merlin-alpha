"""Zero-dependency Python client for Merlin Alpha Public & Lakehouse REST API v1."""
from __future__ import annotations

import gzip
import json
import os
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

PUBLIC_BASE_URL = "https://merlinalpha.com"
API_V1_BASE_URL = "https://app.merlinalpha.com/api/v1/lakehouse"


class MerlinAPIError(RuntimeError):
    """Raised when the Merlin Alpha API returns an HTTP error status."""

    def __init__(self, status: int, message: str, url: str = "") -> None:
        self.status = status
        self.url = url
        super().__init__(f"Merlin API HTTP {status}: {message}" + (f" ({url})" if url else ""))


class MerlinClient:
    """Lightweight client supporting both unauthenticated Public Explorer and authenticated v1 routes.

    Parameters
    ----------
    api_key:
        Optional Bearer token (`mk_live_...`, `mlab_...`, or `mlat_...`). If omitted, falls back to
        the `MERLIN_KEY` environment variable when calling authenticated v1 methods.
    public_base_url:
        Override for `https://merlinalpha.com` (useful for testing).
    v1_base_url:
        Override for `https://app.merlinalpha.com/api/v1/lakehouse`.
    timeout:
        Per-request socket timeout in seconds.
    """

    def __init__(
        self,
        api_key: str | None = None,
        *,
        public_base_url: str = PUBLIC_BASE_URL,
        v1_base_url: str = API_V1_BASE_URL,
        timeout: float = 20.0,
    ) -> None:
        self.api_key = api_key if api_key is not None else os.environ.get("MERLIN_KEY")
        self.public_base_url = public_base_url.rstrip("/")
        self.v1_base_url = v1_base_url.rstrip("/")
        self.timeout = timeout
        self._etags: dict[str, tuple[str, Any]] = {}

    # ------------------------------------------------------------------
    # Core HTTP transport (stdlib only, gzip + ETag 304 support)
    # ------------------------------------------------------------------
    def _request(
        self,
        url: str,
        *,
        params: dict[str, Any] | None = None,
        auth: bool = False,
        expect_text: bool = False,
    ) -> Any:
        clean_params = {k: v for k, v in (params or {}).items() if v is not None and v != ""}
        full_url = f"{url}?{urlencode(clean_params)}" if clean_params else url

        headers = {
            "Accept": "text/csv, text/markdown, text/plain" if expect_text else "application/json",
            "Accept-Encoding": "gzip",
            "User-Agent": "merlin-alpha-python/0.2.0",
        }
        if auth:
            if not self.api_key:
                raise ValueError(
                    "An API key is required for Lakehouse v1 endpoints. "
                    "Pass api_key=... or set MERLIN_KEY (join API early access at https://merlinalpha.com/#early-access)."
                )
            headers["Authorization"] = f"Bearer {self.api_key}"

        cached = self._etags.get(full_url)
        if cached is not None:
            headers["If-None-Match"] = cached[0]

        req = Request(full_url, headers=headers, method="GET")
        try:
            with urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read()
                if (resp.headers.get("Content-Encoding") or "").lower() == "gzip":
                    raw = gzip.decompress(raw)
                text = raw.decode("utf-8")
                parsed = text if expect_text else json.loads(text)
                etag = resp.headers.get("ETag")
                if etag:
                    self._etags[full_url] = (etag, parsed)
                return parsed
        except HTTPError as exc:
            if exc.code == 304 and cached is not None:
                return cached[1]
            detail = ""
            try:
                err_raw = exc.read()
                detail = err_raw.decode("utf-8", "replace")[:300]
            except Exception:
                detail = str(exc.reason)
            raise MerlinAPIError(exc.code, detail or str(exc.reason), full_url) from exc
        except URLError as exc:
            raise MerlinAPIError(0, f"Network error: {exc.reason}", full_url) from exc

    # ------------------------------------------------------------------
    # Public Unauthenticated Explorer API (merlinalpha.com/api/public/*)
    # ------------------------------------------------------------------
    def public_overview(self) -> dict[str, Any]:
        """Return rollout scope and live verified coverage counts."""
        return self._request(f"{self.public_base_url}/api/public/overview")

    def public_screener(
        self,
        *,
        q: str = "",
        country: str = "",
        model: str = "",
        sort: str = "revenue_usd",
        limit: int = 50,
        fmt: str = "json",
    ) -> Any:
        """Screen audited public equities (JSON or formula-safe CSV)."""
        want_csv = fmt.lower() == "csv"
        return self._request(
            f"{self.public_base_url}/api/public/screener",
            params={"q": q, "country": country, "model": model, "sort": sort, "limit": limit, "format": "csv" if want_csv else ""},
            expect_text=want_csv,
        )

    def public_company(self, symbol: str) -> dict[str, Any]:
        """Fetch 19 headline totals, original as-reported lines, segments, KPIs & official filings."""
        slug = quote(symbol.strip().upper(), safe=":")
        return self._request(f"{self.public_base_url}/api/public/company/{slug}")

    def public_company_csv(self, symbol: str) -> str:
        """Download multi-year headline totals as formula-safe CSV."""
        slug = quote(symbol.strip().upper(), safe=":")
        return self._request(
            f"{self.public_base_url}/api/public/company/{slug}",
            params={"format": "csv"},
            expect_text=True,
        )

    def public_company_markdown(self, symbol: str) -> str:
        """Fetch the clean Markdown dossier for any covered global ticker."""
        slug = quote(symbol.strip().upper(), safe=":")
        return self._request(f"{self.public_base_url}/stocks/{slug}.md", expect_text=True)

    def public_filings(self, *, q: str = "", country: str = "", form: str = "", limit: int = 50) -> dict[str, Any]:
        """Search official regulatory filings across 71 regulators."""
        return self._request(
            f"{self.public_base_url}/api/public/filings",
            params={"q": q, "country": country, "form": form, "limit": limit},
        )

    def public_funds(self, *, q: str = "", domicile: str = "", vehicle: str = "", limit: int = 50) -> dict[str, Any]:
        """Search ETFs and global funds in the public snapshot."""
        return self._request(
            f"{self.public_base_url}/api/public/funds",
            params={"q": q, "domicile": domicile, "vehicle": vehicle, "limit": limit},
        )

    def public_list(self, slug: str, *, fmt: str = "json") -> Any:
        """Fetch one of Merlin's curated filing-backed screens (JSON or CSV)."""
        want_csv = fmt.lower() == "csv"
        return self._request(
            f"{self.public_base_url}/api/public/lists/{quote(slug.strip(), safe='')}",
            params={"format": "csv" if want_csv else ""},
            expect_text=want_csv,
        )

    # ------------------------------------------------------------------
    # Authenticated Lakehouse REST API v1 (app.merlinalpha.com)
    # ------------------------------------------------------------------
    def screener(
        self,
        *,
        q: str = "",
        country: str = "",
        model: str = "",
        sort: str = "revenue_usd",
        limit: int = 50,
        offset: int = 0,
        fmt: str = "json",
    ) -> Any:
        """Screen global equities via authenticated Lakehouse API v1."""
        want_csv = fmt.lower() == "csv"
        return self._request(
            f"{self.v1_base_url}/screener",
            params={
                "q": q, "country": country, "model": model, "sort": sort,
                "limit": limit, "offset": offset, "format": "csv" if want_csv else "",
            },
            auth=True,
            expect_text=want_csv,
        )

    def company_financials(self, symbol: str) -> dict[str, Any]:
        """Fetch full multi-year as-reported statements (as filed) + 19 headline totals & restatements."""
        slug = quote(symbol.strip().upper(), safe=":")
        return self._request(f"{self.v1_base_url}/company/{slug}/financials", auth=True)

    def company_filings(self, symbol: str, *, limit: int = 40) -> dict[str, Any]:
        """Fetch official regulatory filing catalog & primary URLs for a company."""
        slug = quote(symbol.strip().upper(), safe=":")
        return self._request(f"{self.v1_base_url}/company/{slug}/filings", params={"limit": limit}, auth=True)

    def company_intelligence(self, symbol: str) -> dict[str, Any]:
        """Fetch extracted segments, operating KPIs, covenants & click-to-filing citations."""
        slug = quote(symbol.strip().upper(), safe=":")
        return self._request(f"{self.v1_base_url}/company/{slug}/intelligence", auth=True)

    def company_ownership(self, symbol: str) -> dict[str, Any]:
        """Fetch institutional 13F holders, Form 4 insiders & EU regulatory shorts."""
        slug = quote(symbol.strip().upper(), safe=":")
        return self._request(f"{self.v1_base_url}/company/{slug}/ownership", auth=True)

    def funds(
        self,
        *,
        q: str = "",
        domicile: str = "",
        vehicle: str = "",
        sort: str = "aum_usd",
        limit: int = 50,
        fmt: str = "json",
    ) -> Any:
        """Search 297,791 global ETFs, European UCITS & non-listed funds."""
        want_csv = fmt.lower() == "csv"
        return self._request(
            f"{self.v1_base_url}/funds",
            params={"q": q, "domicile": domicile, "vehicle": vehicle, "sort": sort, "limit": limit, "format": "csv" if want_csv else ""},
            auth=True,
            expect_text=want_csv,
        )

    def fund_profile(self, fund_id: str) -> dict[str, Any]:
        """Fetch a single ETF or fund dossier (fees, holdings, 12M history, change events)."""
        return self._request(f"{self.v1_base_url}/fund/{quote(fund_id.strip(), safe=':')}", auth=True)

    def fund_closet_indexers(self, *, limit: int = 50, fmt: str = "json") -> Any:
        """Fetch active US equity mutual funds flagged for high overlap vs. cheaper ETFs."""
        want_csv = fmt.lower() == "csv"
        return self._request(
            f"{self.v1_base_url}/fund-closet-indexers",
            params={"limit": limit, "format": "csv" if want_csv else ""},
            auth=True,
            expect_text=want_csv,
        )

    def changes(self, *, since: str = "", limit: int = 100) -> dict[str, Any]:
        """Poll incremental delta feed of newly filed & updated companies."""
        return self._request(f"{self.v1_base_url}/changes", params={"since": since, "limit": limit}, auth=True)

    def bulk_url(self, dataset: str) -> dict[str, Any]:
        """Request a 15-minute presigned Bulk Parquet URL (institutional scope)."""
        return self._request(f"{self.v1_base_url}/bulk/{quote(dataset.strip(), safe='')}", auth=True)
