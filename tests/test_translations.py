"""Tests for manifest, HACS metadata, and 10-language translation parity."""

from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
COMPONENT_DIR = ROOT / "custom_components" / "simple_kiosk"
TRANSLATIONS_DIR = COMPONENT_DIR / "translations"

MANDATORY_LANGUAGES = [
    "en",
    "es",
    "zh-Hans",
    "de",
    "it",
    "fr",
    "pt",
    "ru",
    "pl",
    "nl",
]


def _flatten_keys(data: dict, prefix: str = "") -> set[str]:
    keys: set[str] = set()
    for key, value in data.items():
        full_key = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict):
            keys |= _flatten_keys(value, full_key)
        else:
            assert isinstance(value, str) and value.strip(), (
                f"Empty or non-string translation at {full_key}"
            )
            keys.add(full_key)
    return keys


def test_manifest_and_hacs_metadata() -> None:
    """Verify manifest.json and hacs.json integrity and version alignment."""
    manifest = json.loads((COMPONENT_DIR / "manifest.json").read_text(encoding="utf-8"))
    hacs = json.loads((ROOT / "hacs.json").read_text(encoding="utf-8"))

    assert manifest["domain"] == "simple_kiosk"
    assert manifest["config_flow"] is True
    assert "frontend" in manifest["dependencies"]
    assert "http" in manifest["dependencies"]
    assert "websocket_api" in manifest["dependencies"]
    assert hacs["render_readme"] is True
    assert "filename" not in hacs

    # Verify VERSION constant matches manifest.json
    sys.path.insert(0, str(ROOT))
    from custom_components.simple_kiosk.const import DOMAIN, VERSION

    assert DOMAIN == manifest["domain"]
    assert VERSION == manifest["version"]


def test_all_10_translations_match_strings_json() -> None:
    """Verify all 10 mandatory languages exist and match strings.json keys exactly."""
    base_strings = json.loads(
        (COMPONENT_DIR / "strings.json").read_text(encoding="utf-8")
    )
    expected_keys = _flatten_keys(base_strings)
    assert len(expected_keys) > 0

    for lang in MANDATORY_LANGUAGES:
        lang_file = TRANSLATIONS_DIR / f"{lang}.json"
        assert lang_file.exists(), f"Missing translation file: {lang_file}"
        lang_data = json.loads(lang_file.read_text(encoding="utf-8"))
        lang_keys = _flatten_keys(lang_data)
        assert lang_keys == expected_keys, (
            f"Key mismatch in {lang}.json: "
            f"missing={expected_keys - lang_keys}, extra={lang_keys - expected_keys}"
        )
