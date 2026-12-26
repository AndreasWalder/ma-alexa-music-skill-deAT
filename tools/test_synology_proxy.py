"""Local HTTP tests for the Synology deployment; no external calls or audio."""
from __future__ import annotations
import logging
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from aiohttp import ClientSession
from ma_provider import core, webserver

class SynologyProxyTests(unittest.IsolatedAsyncioTestCase):
    async def test_fail_closed_if_signature_policy_is_not_strict(self):
        for mode in ("off", "warn"):
            with patch.dict(os.environ, {"VERIFY_REQUESTS": mode}):
                server = webserver.MaAlexaWebServer(logging.getLogger("test"), port=0,
                                                     public_only=True)
                self.assertFalse(await server.start())

    async def test_local_routes(self):
        with patch.dict(os.environ, {"VERIFY_REQUESTS": "on"}), \
             patch.object(core, "missing_settings", return_value=[]), \
             patch.object(core, "advertise"), patch.object(core, "warm_up"), \
             patch.object(core, "boot_once"):
            server = webserver.MaAlexaWebServer(logging.getLogger("test"), port=0,
                                                 host="0.0.0.0", public_only=True)
            self.assertEqual(server.host, "127.0.0.1")
            self.assertTrue(await server.start())
            try:
                sockets = server._site._server.sockets
                self.assertTrue(all(s.getsockname()[0] == "127.0.0.1" for s in sockets))
                base = f"http://127.0.0.1:{sockets[0].getsockname()[1]}"
                async with ClientSession() as session:
                    for path in ("/diag", "/captures", "/queue", "/queue/test",
                                 "/mastream/test/1/signature", "/unknown"):
                        async with session.get(base + path) as response:
                            self.assertEqual(response.status, 404, path)
                    for path in ("/queue", "/queue/test/append"):
                        async with session.post(base + path, json={}) as response:
                            self.assertEqual(response.status, 404, path)
                    async with session.get(base + "/healthz") as response:
                        self.assertEqual(response.status, 200)
                        self.assertEqual(await response.json(), {"ok": True})
                    async with session.post(base + "/music", json={}) as response:
                        self.assertEqual(response.status, 403)
                        self.assertIn("unverified request:", await response.text())
            finally:
                await server.stop()

    async def test_legacy_routes_unchanged(self):
        server = webserver.MaAlexaWebServer(logging.getLogger("test"))
        paths = {route.path for route in server._routes()}
        self.assertIn("/diag", paths)
        self.assertIn("/queue", paths)
        self.assertIn("/mastream/{ident}/{expires}/{sig}", paths)

if __name__ == "__main__":
    unittest.main(verbosity=2)
