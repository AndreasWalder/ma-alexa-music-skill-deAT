"""Offline smoke tests for DE/AT deployment; no external calls or playback."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CHECKS = r"""
import json
from unittest.mock import patch
from ma_provider import regional, catalog_sync, handoff, utterance, core, setup_smapi, setup_validate
german = regional.GERMAN
locale = "de-DE" if german else "en-US"
language = "de" if german else "en"
countries = ["DE", "AT"] if german else ["US"]
assert regional.LOCALE == locale
m = setup_smapi.manifest(name=regional.DEFAULT_ALIAS, public_base="https://example.invalid", cert_type="Trusted")["manifest"]
assert m["publishingInformation"]["distributionMode"] == "PRIVATE"
assert m["publishingInformation"]["distributionCountries"] == countries
assert list(m["publishingInformation"]["locales"]) == [locale]
assert list(m["apis"]["music"]["locales"]) == [locale]
assert list(m["privacyAndCompliance"]["locales"]) == [locale]
e = catalog_sync.base("track.test", "Test")
assert e["names"][0]["language"] == language
assert [v["country"] for v in e["locales"]] == countries
assert all(v["language"] == language for v in e["locales"])
assert handoff.is_handoff_phrase(regional.DEFAULT_HANDOFF + (" Wiedergabeliste" if german else " playlist"))
assert handoff.is_handoff_entity("playlist.ma-handoff")
command = utterance.custom_command(regional.DEFAULT_ALIAS, regional.DEFAULT_HANDOFF, "Küche & Bad")
assert command == ("frage hausmusik spiele die Playlist hausmusik auswahl auf Küche und Bad" if german else "ask music assistant to play the my mix playlist on Küche and Bad"), command
assert core._library_intent("spiele meine Favoriten" if german else "play my favorites") == "star"
assert core._library_intent("meine musik" if german else "my music") == "rnd:all"
with patch.object(core.subsonic, "playlists", return_value=[{"name":"Testmix"}]):
    assert core.match_playlist("Testmix Wiedergabeliste" if german else "Testmix playlist") == {"name":"Testmix"}
response = {"header":{"name":"ErrorResponse"}, "payload":{"type":"INVALID_DIRECTIVE", "message":"unverified request: missing Signature"}}
with patch.object(setup_validate, "http_post_json", return_value=(403, json.dumps(response), {})):
    assert setup_validate.check_music_post("https://example.invalid")["ok"]
with patch.object(setup_validate, "http_post_json", return_value=(403, "Access denied", {})):
    assert not setup_validate.check_music_post("https://example.invalid")["ok"]
print(locale, "offline checks OK")
"""
class RegionalTests(unittest.TestCase):
    def run_locale(self, locale, checks=CHECKS):
        with tempfile.TemporaryDirectory() as temp:
            env = dict(os.environ, MA_ALEXA_LOCALE=locale,
                CAPTURE_DIR=temp, QUEUE_STATE_DIR=temp, MA_CACHE_DIR=temp,
                PREWARM="0", MA_CACHE_PREFETCH="0")
            return subprocess.run([sys.executable, "-c", checks], cwd=ROOT, env=env,
                                  text=True, capture_output=True)
    def test_de(self):
        result = self.run_locale("de-DE")
        self.assertEqual(result.returncode, 0, result.stderr)
    def test_en(self):
        result = self.run_locale("en-US")
        self.assertEqual(result.returncode, 0, result.stderr)
    def test_invalid(self):
        result = self.run_locale("invalid", "from ma_provider import regional")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("MA_ALEXA_LOCALE must be", result.stderr)

if __name__ == "__main__":
    unittest.main(verbosity=2)
