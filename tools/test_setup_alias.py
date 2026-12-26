"""Offline regression tests for the first-install alias gate."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ma_provider import setup_steps, setup_state, smapi_rest, subsonic


class AliasGate(unittest.TestCase):
    def setUp(self):
        self.state = {**setup_state.DEFAULTS, "endpoint_ok": True}

    def prerequisites_ready(self, state, *, connected=True):
        with patch.object(subsonic, "configured", return_value=True), \
             patch.object(smapi_rest, "connected", return_value=connected), \
             patch.object(setup_steps, "_amazon_traffic", return_value=False):
            rows = {r["key"]: r["done"] for r in setup_steps.progress(state)}
        return all(rows[k] for k in ("server", "endpoint", "amazon", "alias"))

    def test_first_install_unlocks_with_config_alias(self):
        self.assertFalse(self.prerequisites_ready(self.state))
        view = setup_steps.with_configured_alias(self.state, " hausmusik ")
        self.assertTrue(self.prerequisites_ready(view))
        self.assertEqual(view["alias"], "hausmusik")
        self.assertEqual(self.state["alias"], "")

    def test_blank_alias_still_blocks(self):
        view = setup_steps.with_configured_alias(self.state, "   ")
        self.assertFalse(self.prerequisites_ready(view))

    def test_existing_skill_alias_is_preserved(self):
        state = {**self.state, "skill_id": "test-skill", "alias": "registered"}
        view = setup_steps.with_configured_alias(state, "different")
        self.assertEqual(view["alias"], "registered")

    def test_endpoint_and_oauth_gates_remain(self):
        view = setup_steps.with_configured_alias(self.state, "hausmusik")
        self.assertFalse(self.prerequisites_ready(view, connected=False))
        self.assertFalse(self.prerequisites_ready({**view, "endpoint_ok": False}))


if __name__ == "__main__":
    unittest.main(verbosity=2)
