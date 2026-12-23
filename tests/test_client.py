"""Unit tests for merlin_alpha.MerlinClient (zero external network calls)."""
import gzip
import io
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from merlin_alpha import MerlinAPIError, MerlinClient


class _FakeResp:
    def __init__(self, body: bytes, headers: dict[str, str] | None = None):
        self._body = body
        self.headers = headers or {}

    def read(self) -> bytes:
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class MerlinClientTests(unittest.TestCase):
    def test_public_screener_parses_gzip_and_caches_etag_304(self):
        payload = {"ok": True, "rows": [{"symbol": "ASML", "country": "NL", "revenueUsd": 30590000000.0}]}
        gz = gzip.compress(json.dumps(payload).encode("utf-8"))
        client = MerlinClient()

        with patch("merlin_alpha.client.urlopen") as m_open:
            m_open.return_value = _FakeResp(gz, {"Content-Encoding": "gzip", "ETag": 'W/"v1-abc"'})
            res1 = client.public_screener(country="NL")
            self.assertEqual(res1["rows"][0]["symbol"], "ASML")
            req1 = m_open.call_args[0][0]
            self.assertIn("country=NL", req1.full_url)
            self.assertNotIn("Authorization", req1.headers)

        with patch("merlin_alpha.client.urlopen") as m_open:
            m_open.side_effect = HTTPError(req1.full_url, 304, "Not Modified", {}, io.BytesIO(b""))
            res2 = client.public_screener(country="NL")
            self.assertEqual(res2, res1)
            req2 = m_open.call_args[0][0]
            self.assertEqual(req2.get_header("If-none-match"), 'W/"v1-abc"')

    def test_public_company_csv_returns_raw_text(self):
        client = MerlinClient()
        csv_bytes = b"symbol,currency,fy,revenue\nAAPL,USD,2025,416161000000\n"
        with patch("merlin_alpha.client.urlopen", return_value=_FakeResp(csv_bytes)):
            txt = client.public_company_csv("AAPL")
        self.assertIn("AAPL,USD,2025", txt)

    def test_authenticated_endpoints_require_key_and_send_bearer(self):
        no_key = MerlinClient(api_key="")
        with self.assertRaises(ValueError):
            no_key.company_financials("ASML")

        client = MerlinClient(api_key="mk_live_example_test")
        body = json.dumps({"symbol": "ASML", "annual": []}).encode("utf-8")
        with patch("merlin_alpha.client.urlopen", return_value=_FakeResp(body)) as m_open:
            res = client.company_financials("ASML")
            self.assertEqual(res["symbol"], "ASML")
            req = m_open.call_args[0][0]
            self.assertEqual(req.get_header("Authorization"), "Bearer mk_live_example_test")

    def test_http_error_raises_merlin_api_error(self):
        client = MerlinClient(api_key="mk_live_example_test")
        with patch("merlin_alpha.client.urlopen") as m_open:
            m_open.side_effect = HTTPError(
                "https://app.merlinalpha.com/api/v1/lakehouse/company/BAD/financials",
                404, "Not Found", {}, io.BytesIO(b'{"error":"Not found"}'),
            )
            with self.assertRaises(MerlinAPIError) as ctx:
                client.company_financials("BAD")
            self.assertEqual(ctx.exception.status, 404)


if __name__ == "__main__":
    unittest.main()
