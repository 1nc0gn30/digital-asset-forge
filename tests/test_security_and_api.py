"""Comprehensive HTTP Security, API, In-Memory ZIP, MCP, CLI & TUI Tests for Digital Asset Forge v2.6.0."""

import http.client
import io
import json
import os
import subprocess
import sys
import threading
import unittest
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from digital_asset_forge import __version__
from digital_asset_forge.server import create_server


class TestSecurityAndAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = create_server(port=0, host="127.0.0.1")
        cls.port = cls.httpd.server_port
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.thread.join(timeout=3)

    def _request(self, method: str, path: str, body=None, headers=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        hdrs = dict(headers or {})
        if "Host" not in hdrs:
            hdrs["Host"] = f"127.0.0.1:{self.port}"
        if isinstance(body, (dict, list)):
            body = json.dumps(body).encode("utf-8")
            hdrs.setdefault("Content-Type", "application/json")
        elif isinstance(body, str):
            body = body.encode("utf-8")
        try:
            conn.request(method, path, body=body, headers=hdrs)
            resp = conn.getresponse()
            data = resp.read()
            return resp.status, dict(resp.getheaders()), data
        finally:
            conn.close()

    def _assert_security_headers(self, headers):
        lower = {k.lower(): v for k, v in headers.items()}
        self.assertEqual(lower.get("x-frame-options"), "SAMEORIGIN")
        self.assertEqual(lower.get("x-content-type-options"), "nosniff")
        self.assertEqual(lower.get("referrer-policy"), "strict-origin-when-cross-origin")
        self.assertIn("default-src 'self'", lower.get("content-security-policy", ""))
        self.assertIn("http://127.0.0.1:*", lower.get("content-security-policy", ""))
        self.assertEqual(lower.get("vary"), "Origin")

    def test_health_get_head_and_alias(self):
        for ep in ("/health", "/api/health"):
            status, hdrs, body = self._request("GET", ep)
            self.assertEqual(status, 200)
            self._assert_security_headers(hdrs)
            payload = json.loads(body.decode("utf-8"))
            self.assertEqual(payload["status"], "healthy")
            self.assertEqual(payload["version"], __version__)
            self.assertEqual(payload["port"], self.port)

            h_status, h_hdrs, h_body = self._request("HEAD", ep)
            self.assertEqual(h_status, 200)
            self.assertEqual(h_body, b"")
            self._assert_security_headers(h_hdrs)

        for ep in ("/", "/api/stats", "/api/ratios"):
            h_status, h_hdrs, h_body = self._request("HEAD", ep)
            self.assertEqual(h_status, 200, ep)
            self.assertEqual(h_body, b"")
            self._assert_security_headers(h_hdrs)

    def test_host_allowlist_blocks_foreign_host(self):
        for method, path in (
            ("GET", "/health"),
            ("HEAD", "/health"),
            ("OPTIONS", "/api/generate_pack"),
            ("POST", "/api/generate_pack"),
        ):
            status, hdrs, body = self._request(method, path, body={} if method == "POST" else None, headers={"Host": "evil.example.invalid"})
            self.assertEqual(status, 403, f"{method} {path}")
            self._assert_security_headers(hdrs)
            if method != "HEAD":
                self.assertIn("error", json.loads(body.decode("utf-8")))

    def test_cors_exact_port_pinning(self):
        spoof_origin = f"http://127.0.0.1:{self.port}0"
        evil_origin = "https://evil.example.invalid"

        # Untrusted GET omits ACAO
        for bad in (spoof_origin, evil_origin, "http://127.0.0.1:8000"):
            status, hdrs, _ = self._request("GET", "/health", headers={"Origin": bad})
            self.assertEqual(status, 200)
            lower = {k.lower(): v for k, v in hdrs.items()}
            self.assertNotIn("access-control-allow-origin", lower)

        # Untrusted POST & OPTIONS return 403 JSON
        for bad in (spoof_origin, evil_origin, "http://127.0.0.1:8000"):
            for method in ("POST", "OPTIONS"):
                status, hdrs, body = self._request(method, "/api/generate_pack", body={} if method == "POST" else None, headers={"Origin": bad})
                self.assertEqual(status, 403, f"{method} {bad}")
                self._assert_security_headers(hdrs)
                self.assertIn("error", json.loads(body.decode("utf-8")))

        # Trusted active port and :3000 pass and echo ACAO
        for good in (f"http://127.0.0.1:{self.port}", "http://127.0.0.1:3000"):
            status, hdrs, _ = self._request("OPTIONS", "/api/generate_pack", headers={"Origin": good})
            self.assertEqual(status, 204)
            lower = {k.lower(): v for k, v in hdrs.items()}
            self.assertEqual(lower.get("access-control-allow-origin"), good)

    def test_directory_listing_traversal_and_404_json(self):
        for p in ("/assets/", "/assets", "/../package.json", "/%2e%2e/package.json"):
            status, hdrs, body = self._request("GET", p)
            self.assertEqual(status, 403, p)
            self._assert_security_headers(hdrs)
            self.assertIn("error", json.loads(body.decode("utf-8")))

        for p in ("/api/nonexistent", "/nonexistent-404"):
            status, hdrs, body = self._request("GET", p)
            self.assertEqual(status, 404, p)
            self._assert_security_headers(hdrs)
            self.assertIn("error", json.loads(body.decode("utf-8")))

    def test_post_body_limit_413(self):
        oversized = b'{"artwork_title":"' + (b"A" * 1_100_000) + b'"}'
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        try:
            try:
                conn.request(
                    "POST",
                    "/api/generate_pack",
                    body=oversized,
                    headers={"Host": f"127.0.0.1:{self.port}", "Content-Type": "application/json"},
                )
            except (BrokenPipeError, ConnectionResetError):
                pass
            resp = conn.getresponse()
            body = resp.read()
            self.assertEqual(resp.status, 413)
            self.assertIn("error", json.loads(body.decode("utf-8")))
        finally:
            conn.close()

    def test_malformed_types_return_400_without_disconnect(self):
        status, hdrs, body = self._request("POST", "/api/generate_pack", body="[1,2,3]")
        self.assertEqual(status, 400)
        self._assert_security_headers(hdrs)
        self.assertIn("error", json.loads(body.decode("utf-8")))

        status, hdrs, body = self._request("POST", "/api/validate_dpi", body={"pixel_width": "abc"})
        self.assertEqual(status, 400)
        self.assertIn("error", json.loads(body.decode("utf-8")))

        status, hdrs, body = self._request("POST", "/api/generate_pack", body={"artwork_title": "X" * 300})
        self.assertEqual(status, 400)
        self.assertIn("error", json.loads(body.decode("utf-8")))

    def test_export_bundle_returns_valid_zip(self):
        status, hdrs, body = self._request(
            "POST",
            "/api/export_bundle",
            body={
                "artwork_title": "Bauhaus!! ../../Gold Horizon",
                "artist_name": "1nc0gn30",
                "niche": "geometric",
                "retail_price_usd": 7.50,
            },
        )
        self.assertEqual(status, 200)
        self._assert_security_headers(hdrs)
        lower = {k.lower(): v for k, v in hdrs.items()}
        self.assertEqual(lower.get("content-type"), "application/zip")
        disp = lower.get("content-disposition", "")
        self.assertIn('filename="bauhaus-gold-horizon-digital-asset-forge-pack.zip"', disp)

        with zipfile.ZipFile(io.BytesIO(body), "r") as zf:
            names = set(zf.namelist())
            self.assertEqual(names, {"manifest.json", "PRINTING_GUIDE.md", "etsy_listing.json"})
            manifest = json.loads(zf.read("manifest.json").decode("utf-8"))
            self.assertEqual(manifest["total_files"], 6)
            listing = json.loads(zf.read("etsy_listing.json").decode("utf-8"))
            self.assertEqual(listing["tags_count"], 13)
            guide = zf.read("PRINTING_GUIDE.md").decode("utf-8")
            self.assertIn("PRINTING & FRAMING GUIDE", guide)

    def test_mcp_stdio_protocol_and_zero_path_leak(self):
        env = dict(os.environ, PYTHONPATH=str(SRC_DIR))
        requests = "\n".join(
            [
                json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}),
                json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}),
                json.dumps(
                    {
                        "jsonrpc": "2.0",
                        "id": 3,
                        "method": "tools/call",
                        "params": {"name": "nonexistent_tool", "arguments": {}},
                    }
                ),
            ]
        ) + "\n"
        proc = subprocess.run(
            [sys.executable, "-m", "digital_asset_forge.mcp_server"],
            input=requests,
            text=True,
            capture_output=True,
            env=env,
            timeout=10,
            check=True,
        )
        lines = [json.loads(line) for line in proc.stdout.strip().splitlines()]
        self.assertEqual(len(lines), 3)
        self.assertEqual(lines[0]["result"]["serverInfo"]["version"], __version__)
        self.assertEqual(len(lines[1]["result"]["tools"]), 6)
        self.assertEqual(lines[2]["id"], 3)
        self.assertIn("error", lines[2])
        self.assertNotIn("Traceback", json.dumps(lines[2]))
        self.assertNotIn("/home/", json.dumps(lines[2]))

    def test_cli_and_tui_subcommands(self):
        cli_bin = str(REPO_ROOT / "bin" / "digital-asset-forge")
        tui_bin = str(REPO_ROOT / "bin" / "digital-asset-forge-tui")

        r1 = subprocess.run([cli_bin, "desktop", "--dry-run", "--json"], text=True, capture_output=True, check=True)
        d1 = json.loads(r1.stdout)
        self.assertEqual(d1["action"], "desktop")
        self.assertEqual(d1["version"], __version__)
        self.assertNotIn("/home/", r1.stdout)

        r2 = subprocess.run([cli_bin, "status", "--json"], text=True, capture_output=True, check=True)
        d2 = json.loads(r2.stdout)
        self.assertEqual(d2["version"], __version__)
        self.assertEqual(d2["ratio_family_count"], 5)

        r3 = subprocess.run([tui_bin, "--status"], text=True, capture_output=True, check=True)
        self.assertIn("Digital Asset Forge v" + __version__, r3.stdout)
        self.assertIn("2 ZIPs", r3.stdout)

        r4 = subprocess.run([tui_bin, "--json"], text=True, capture_output=True, check=True)
        d4 = json.loads(r4.stdout)
        self.assertEqual(d4["version"], __version__)
        self.assertEqual(d4["etsy_delivery_plan"]["total_zip_archives"], 2)
        self.assertNotIn("canvasui", r4.stdout)


if __name__ == "__main__":
    unittest.main()
