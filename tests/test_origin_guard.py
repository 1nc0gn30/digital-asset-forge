"""Exact-port loopback Origin guard tests (CSRF / cross-site read & port-suffix defense)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))
from digital_asset_forge.server import _is_local_origin


class TestOriginGuard(unittest.TestCase):
    def test_allowed_exact_ports(self):
        for o in (
            None,
            "",
            "http://127.0.0.1:8118",
            "http://localhost:8118",
            "http://[::1]:8118",
            "http://127.0.0.1:3000",
            "http://localhost:3000",
            "http://[::1]:3000",
        ):
            self.assertTrue(_is_local_origin(o, active_port=8118), o)

    def test_blocked_remote_and_wrong_ports(self):
        for o in (
            "https://evil.example.invalid",
            "http://127.0.0.1:81180",
            "http://127.0.0.1:181180",
            "http://127.0.0.1:8000",
            "http://localhost:8080",
            "http://[::1]:1",
            "http://127.0.0.1",
            "null",
            "http://127.0.0.1.evil.com:8118",
            "file://",
            "chrome-extension://abc",
        ):
            self.assertFalse(_is_local_origin(o, active_port=8118), o)


if __name__ == "__main__":
    unittest.main()
