"""Offline regression tests for the V0.4 OAuth repair, no real Amazon account."""
from __future__ import annotations

import logging
import os
from pathlib import Path
import stat
import sys
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, Mock, patch
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from aiohttp import ClientSession
from ma_provider import core, lwa_credentials, setup_ops, smapi_rest, webserver


class Credentials(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.config = SimpleNamespace(
            decrypt_string=Mock(side_effect=lambda s: {"encrypted-test": "actual-secret"}.get(s, s)),
            get_provider_config=AsyncMock(return_value=SimpleNamespace(get_value=lambda key: "encrypted-test")))
        self.mass = SimpleNamespace(config=self.config)

    async def resolve(self, value, instance="instance"):
        return await lwa_credentials.resolve(self.mass, instance, {"secret": value}, "secret", "Client Secret")

    async def test_plain_new_value_wins(self):
        self.assertEqual(await self.resolve(" new-secret "), "new-secret")
        self.config.get_provider_config.assert_not_awaited()

    async def test_encrypted_value_is_decrypted(self):
        self.assertEqual(await self.resolve("encrypted-test"), "actual-secret")

    async def test_mask_is_resolved_from_saved_config(self):
        self.assertEqual(await self.resolve(lwa_credentials.MASKED), "actual-secret")
        self.config.get_provider_config.assert_awaited_once_with("instance")

    async def test_mask_without_saved_config_is_rejected(self):
        with self.assertRaisesRegex(lwa_credentials.CredentialError, "Re-enter"):
            await self.resolve(lwa_credentials.MASKED, instance=None)
        self.config.decrypt_string.assert_not_called()

    async def test_decryption_failure_does_not_send_or_echo_value(self):
        self.config.decrypt_string.side_effect = ValueError("sensitive-value")
        with self.assertRaises(lwa_credentials.CredentialError) as err:
            await self.resolve("sensitive-value")
        self.assertNotIn("sensitive-value", str(err.exception))
        self.config.get_provider_config.assert_not_awaited()

    async def test_explicit_blank_does_not_restore_old_value(self):
        with self.assertRaises(lwa_credentials.CredentialError):
            await self.resolve("")
        self.config.get_provider_config.assert_not_awaited()


class Consent(unittest.TestCase):
    def setUp(self):
        self.public = patch.object(core, "PUBLIC_BASE", "https://example.invalid")
        self.public.start()
        self.addCleanup(self.public.stop)
        setup_ops.cancel_amazon_link()
        self.addCleanup(setup_ops.cancel_amazon_link)

    def begin(self):
        result = setup_ops.begin_amazon_link("client-id", "client-secret")
        self.assertTrue(result.ok)
        state = parse_qs(urlparse(result.detail).query)["state"][0]
        return result.detail, state

    def test_mask_is_never_passed_to_oauth(self):
        with patch.object(smapi_rest, "begin") as begin:
            self.assertFalse(setup_ops.begin_amazon_link("client-id", lwa_credentials.MASKED).ok)
            begin.assert_not_called()

    def test_link_does_not_contain_secret_and_expires(self):
        url, _ = self.begin()
        self.assertEqual(setup_ops.pending_authorization_url(), url)
        self.assertNotIn("client-secret", url)
        self.assertEqual(urlparse(url).hostname, "www.amazon.com")
        setup_ops._PENDING["at"] = time.time() - setup_ops.CONSENT_TTL - 1
        self.assertEqual(setup_ops.pending_authorization_url(), "")
        self.assertFalse(setup_ops._PENDING)

    def test_forged_and_unicode_state_do_not_cancel_valid_consent(self):
        url, state = self.begin()
        with patch.object(smapi_rest, "complete", return_value={}) as complete:
            for fake in ("wrong", "falsch-ä", ""):
                self.assertFalse(setup_ops.complete_amazon_link("code", fake).ok)
                self.assertEqual(setup_ops.pending_authorization_url(), url)
            self.assertTrue(setup_ops.complete_amazon_link("code", state).ok)
            self.assertFalse(setup_ops.complete_amazon_link("code", state).ok)
            complete.assert_called_once()
            self.assertEqual(setup_ops.pending_authorization_url(), "")

    def test_invalid_client_is_explained_without_upstream_secret(self):
        _, state = self.begin()
        with patch.object(smapi_rest, "complete", side_effect=smapi_rest.SmapiError(
                "token request failed: 401", 401, '{"error":"invalid_client","error_description":"sensitive-value"}')):
            result = setup_ops.complete_amazon_link("code", state)
        self.assertFalse(result.ok)
        self.assertIn("invalid_client", result.detail)
        self.assertIn("Client Secret", result.detail)
        self.assertNotIn("sensitive-value", result.detail)
        self.assertEqual(setup_ops.pending_authorization_url(), "")

    def test_declined_consent_consumes_only_matching_state(self):
        url, state = self.begin()
        self.assertFalse(setup_ops.reject_amazon_link("fake", "access_denied").ok)
        self.assertEqual(setup_ops.pending_authorization_url(), url)
        self.assertIn("access_denied", setup_ops.reject_amazon_link(state, "access_denied").detail)
        self.assertEqual(setup_ops.pending_authorization_url(), "")

    def test_token_file_is_not_world_readable(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(smapi_rest, "_STATE_DIR", Path(tmp)):
            smapi_rest.save_credentials({"client_secret": "test", "refresh_token": "test"})
            path = Path(tmp) / "smapi-credentials.json"
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
            self.assertEqual(list(Path(tmp).iterdir()), [path])


class PublicCallback(unittest.IsolatedAsyncioTestCase):
    async def test_callback_and_privacy_over_real_loopback(self):
        with patch.dict(os.environ, {"VERIFY_REQUESTS": "on"}), \
             patch.object(core, "missing_settings", return_value=[]), \
             patch.object(core, "advertise"), patch.object(core, "warm_up"), \
             patch.object(core, "boot_once"), \
             patch.object(core, "PUBLIC_BASE", "https://example.invalid"), \
             patch.object(smapi_rest, "complete", return_value={}):
            server = webserver.MaAlexaWebServer(logging.getLogger("test"), port=0, public_only=True)
            self.assertTrue(await server.start())
            try:
                url = setup_ops.begin_amazon_link("client-id", "client-secret").detail
                state = parse_qs(urlparse(url).query)["state"][0]
                base = f"http://127.0.0.1:{server._site._server.sockets[0].getsockname()[1]}"
                async with ClientSession() as session:
                    async with session.get(base + "/setup/oauth/callback", params={"code": "test", "state": state}) as response:
                        self.assertEqual(response.status, 200)
                        self.assertEqual(response.headers["Cache-Control"], "no-store")
                        self.assertEqual(response.headers["Referrer-Policy"], "no-referrer")
                        self.assertIn("Connected to Amazon", await response.text())
                    async with session.get(base + "/privacy") as response:
                        self.assertEqual(response.status, 200)
                        body = await response.text()
                        self.assertIn("refresh tokens", body)
                        self.assertIn("sent to Amazon", body)
                        self.assertNotIn("No user data is collected", body)
                    async with session.get(base + "/diag") as response:
                        self.assertEqual(response.status, 404)
            finally:
                setup_ops.cancel_amazon_link()
                await server.stop()


if __name__ == "__main__":
    unittest.main(verbosity=2)
