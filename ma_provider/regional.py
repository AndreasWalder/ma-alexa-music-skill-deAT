"""Deployment locale for this experimental private Alexa Music Skill.

Set MA_ALEXA_LOCALE before the provider starts. Keep separate MA data folders
when testing different locales; catalog IDs and skill IDs are persisted.
"""
from __future__ import annotations

import os

LOCALE = os.environ.get("MA_ALEXA_LOCALE", "en-US").strip()
if LOCALE not in ("en-US", "de-DE"):
    raise ValueError("MA_ALEXA_LOCALE must be en-US or de-DE")

GERMAN = LOCALE == "de-DE"
LANGUAGE = "de" if GERMAN else "en"
COUNTRIES = ("DE", "AT") if GERMAN else ("US",)
AMAZON_DOMAIN = "amazon.de" if GERMAN else "amazon.com"
DEFAULT_ALIAS = "hausmusik" if GERMAN else "music assistant"
DEFAULT_HANDOFF = "hausmusik auswahl" if GERMAN else "my mix"


def catalog_locales() -> list[dict[str, str]]:
    return [{"country": country, "language": LANGUAGE} for country in COUNTRIES]
