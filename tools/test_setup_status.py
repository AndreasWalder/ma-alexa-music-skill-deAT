"""Offline regression for Vue I18n fallback labels containing SMAPI errors."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ma_provider import setup_ops, smapi_rest


class StatusDisplay(unittest.TestCase):
    def test_amazon_json_reply_is_literal_text(self):
        error = smapi_rest.SmapiError("POST /v1/skills failed: 400", 400,
            '{"message":"locale rejected","violations":[{"message":"invalid @ value | $x"}]}')
        raw = setup_ops.error_text(error)
        visible = setup_ops.display_status(raw)
        self.assertIn("400", visible)
        self.assertIn("locale rejected", visible)
        self.assertIn("violations", visible)
        self.assertFalse(any(c in visible for c in "{}@$|"))
        self.assertIn('{"message"', raw)

    def test_normal_status_is_unchanged(self):
        normal = 'Connected. The invocation name is "hausmusik". https://example.invalid/healthz'
        self.assertEqual(setup_ops.display_status(normal), normal)

    def test_all_reserved_characters_in_rows_are_neutralized(self):
        original = 'OK: skill name {name} @:vendor $1 | two\n  tracks: failed, {"error": "x"}'
        visible = setup_ops.display_status(original)
        self.assertEqual(visible.count("\n"), 1)
        self.assertIn("tracks: failed", visible)
        self.assertEqual(setup_ops.display_status(visible), visible)
        self.assertFalse(any(c in visible for c in "{}@$|"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
