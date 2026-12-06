"""Contrato local: nunca requiere clave, red ni créditos. stdlib unittest."""
import asyncio
import os
from pathlib import Path
import sys
import unittest
from urllib.error import HTTPError, URLError
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from croma_infra import CromaClient, CromaError
from croma_infra.client import NORM, PROPERTY, _http
from croma_infra.demo import demo_client


class CromaTests(unittest.TestCase):
    def client(self, data=None, status=200, body=None):
        self.calls = []

        def transport(path, payload, key, timeout):
            self.calls.append((path, payload))
            return status, {"x-request-id": "test-id"}, body if body is not None else {"data": data}

        return CromaClient("test-secret", transport=transport)

    def test_request_and_evidence(self):
        client = self.client({"found": True, "property": {"land_area": None},
                              "checked_at": "2026-12-01", "served_from": "copy"})
        result = client.property("Providencia", "18-1")
        self.assertEqual(self.calls, [(PROPERTY, {"comuna": "Providencia", "block": 18, "lot": 1})])
        self.assertIsNone(result.data["property"]["land_area"])
        self.assertEqual(result.source_checked_at, "2026-12-01")
        self.assertEqual(result.request_id, "test-id")
        self.assertTrue(result.requires_confirmation)
        self.assertNotIn("test-secret", str(result.to_dict()))

    def test_not_found_is_not_empty_property(self):
        result = self.client({"found": False}).property("Providencia", "18-1")
        self.assertEqual(result.status, "not_found")

    def test_stale_is_visible(self):
        result = self.client({"found": True, "property": {}, "served_from": "stale"}).property("Santiago", "18-1")
        self.assertEqual(result.status, "stale")

    def test_http_errors_no_retry_no_remote_body(self):
        for status, kind in [(202, "pending_job"), (401, "authentication"),
                             (402, "credits_exhausted"), (403, "forbidden"),
                             (429, "rate_limit"), (503, "upstream")]:
            with self.subTest(status=status):
                client = self.client(status=status, body={"error": "test-secret"})
                with self.assertRaises(CromaError) as caught:
                    client.property("Santiago", "18-1")
                self.assertEqual(caught.exception.kind, kind)
                self.assertNotIn("test-secret", str(caught.exception))
                self.assertEqual(len(self.calls), 1)

    def test_malformed_success_is_error(self):
        for body in [{}, {"data": []}, {"data": {"found": "false"}},
                     {"data": {"found": True, "property": None}}]:
            with self.subTest(body=body):
                with self.assertRaises(CromaError):
                    self.client(body=body).property("Santiago", "18-1")

    def test_invalid_inputs_make_no_calls(self):
        client = self.client()
        for rol in ["18", "1-2-3", "0-1", "1--2", "x-2", "１-２"]:
            with self.subTest(rol=rol), self.assertRaises(ValueError):
                client.property("Providencia", rol)
        with self.assertRaises(ValueError):
            client.search_norms("ley", per_page=51)
        with self.assertRaises(ValueError):
            client.norm("13560", offset=-1)
        with self.assertRaises(ValueError):
            client.property(" ", "18-1")
        self.assertEqual(self.calls, [])

    def test_norm_pagination_preserved_not_fetched_automatically(self):
        data = {"found": True, "as_of": "2026-12-01", "norm": {
            "has_more": True, "next_offset": 20, "articles": [], "official_url": "https://www.bcn.cl"}}
        result = self.client(data).norm("13560", offset=0, limit=20)
        self.assertTrue(result.data["norm"]["has_more"])
        self.assertEqual(self.calls, [(NORM, {"norm_id": "13560", "offset": 0, "limit": 20})])

    def test_search_contract(self):
        client = self.client({"results": [], "as_of": "2026-12-01"})
        client.search_norms("edificación", page=2)
        result = client.search_articles("recepción", norm_id="13560")
        self.assertEqual(self.calls[0][1]["page"], 2)
        self.assertEqual(self.calls[1][1]["norm_id"], "13560")
        self.assertEqual(result.source, "BCN Ley Chile")

    def test_environment_alias_and_missing_key(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(CromaError):
                CromaClient()
        with patch.dict(os.environ, {"CROMA_KEY": "alias"}, clear=True):
            CromaClient()
        with self.assertRaises(CromaError):
            CromaClient("key\nvalue")

    def test_async_and_demo_never_use_network(self):
        with patch("urllib.request.OpenerDirector.open", side_effect=AssertionError("red prohibida")):
            async def run():
                client = demo_client()
                return await asyncio.gather(client.aproperty("Providencia", "18-1"),
                                            client.anorm("13560"), client.asearch_norms("ley"),
                                            client.asearch_articles("permiso"))
            results = asyncio.run(run())
        self.assertTrue(all(result.synthetic for result in results))

    def test_http_transport_json_headers_timeout(self):
        response = unittest.mock.MagicMock()
        response.__enter__.return_value = response
        response.status = 200
        response.headers = {"X-Request-Id": "r1"}
        response.read.return_value = b'{"data":{"found":false}}'
        with patch("urllib.request.OpenerDirector.open", return_value=response) as opened:
            status, headers, body = _http(PROPERTY, {"comuna": "Santiago"}, "test-key", 5)
        request = opened.call_args.args[0]
        self.assertEqual(request.full_url, "https://api.croma.run" + PROPERTY)
        self.assertEqual(request.get_header("Authorization"), "Bearer test-key")
        self.assertEqual(opened.call_args.kwargs["timeout"], 5)
        self.assertEqual(status, 200)
        self.assertFalse(body["data"]["found"])

    def test_transport_network_and_invalid_json_are_sanitized(self):
        with patch("urllib.request.OpenerDirector.open", side_effect=URLError("test-secret")):
            with self.assertRaises(CromaError) as caught:
                _http(PROPERTY, {}, "test-secret", 5)
        self.assertEqual(caught.exception.kind, "network")
        self.assertNotIn("test-secret", str(caught.exception))
        response = unittest.mock.MagicMock()
        response.__enter__.return_value = response
        response.status, response.headers = 200, {}
        response.read.return_value = b"not-json"
        with patch("urllib.request.OpenerDirector.open", return_value=response):
            with self.assertRaises(CromaError) as caught:
                _http(PROPERTY, {}, "test-secret", 5)
        self.assertEqual(caught.exception.kind, "invalid_json")

    def test_transport_http_failure_and_redirect_do_not_follow(self):
        error = HTTPError("https://api.croma.run", 401, "test-secret", {}, None)
        with patch("urllib.request.OpenerDirector.open", side_effect=error):
            self.assertEqual(_http(PROPERTY, {}, "test-secret", 5), (401, {}, None))
        from croma_infra.client import _NoRedirect
        self.assertIsNone(_NoRedirect().redirect_request(None, None, 302, "", {}, "https://other.test"))

    def test_cli_demo_and_live_without_key(self):
        from contextlib import redirect_stdout, redirect_stderr
        from io import StringIO
        from croma_infra.__main__ import main
        import json

        output = StringIO()
        with patch.object(sys, "argv", ["croma_infra", "predio", "Providencia", "18-1"]):
            with redirect_stdout(output):
                self.assertEqual(main(), 0)
        self.assertTrue(json.loads(output.getvalue())["synthetic"])
        with patch.dict(os.environ, {}, clear=True):
            with patch.object(sys, "argv", ["croma_infra", "--live", "norma", "13560"]):
                with redirect_stderr(StringIO()) as errors:
                    self.assertEqual(main(), 1)
        self.assertIn("missing_api_key", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
