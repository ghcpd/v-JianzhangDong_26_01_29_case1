"""
Auto-generated verification script for case_after.

- Verifies Edge user agent data is modern (>=114) with richer metadata.
- Validates FakeUserAgent normalization, filtering, and backward compatibility.
- Writes PASS/FAIL summary to logs/test_run.log (creates logs/ if missing).
"""

from __future__ import annotations

import json
import os
import re
import sys
import traceback
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, List, Optional, Sequence, Tuple

ROOT = Path(__file__).parent
SRC = ROOT / "src"
DATA_FILE = SRC / "fake_useragent" / "data" / "browsers.json"
LOG_DIR = ROOT / "logs"
LOG_FILE = LOG_DIR / "test_run.log"

# Ensure src is on sys.path
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from fake_useragent import FakeUserAgent  # noqa: E402

VERSION_REGEX = re.compile(r"(?:EdgA|EdgiOS|Edg|Edge)[/ ](\d+(?:\.\d+)*)")


def version_tuple(v: Any) -> Optional[Tuple[int, ...]]:
    if v is None:
        return None
    if isinstance(v, (int, float)):
        parts = str(v).split(".")
    else:
        parts = re.findall(r"\d+", str(v))
    try:
        return tuple(int(p) for p in parts)
    except ValueError:
        return None


def extract_version_from_ua(ua: str) -> Optional[str]:
    if not ua:
        return None
    m = VERSION_REGEX.search(ua)
    return m.group(1) if m else None


@dataclass
class CheckResult:
    name: str
    passed: bool
    message: str = ""


class TestHarness:
    def __init__(self) -> None:
        self.results: List[CheckResult] = []

    def check(self, name: str, fn: Callable[[], Any]) -> None:
        try:
            fn()
            self.results.append(CheckResult(name, True, ""))
        except AssertionError as ae:
            self.results.append(CheckResult(name, False, str(ae)))
        except Exception:
            self.results.append(CheckResult(name, False, traceback.format_exc()))

    @property
    def passed(self) -> bool:
        return all(r.passed for r in self.results)

    def summary(self) -> str:
        lines = []
        lines.append("=" * 72)
        lines.append("AUTO TEST SUMMARY (case_after)")
        lines.append("=" * 72)
        for r in self.results:
            status = "PASS" if r.passed else "FAIL"
            lines.append(f"[{status}] {r.name}")
            if r.message:
                lines.append(f"    {r.message.strip()}")
        lines.append("=" * 72)
        lines.append(f"OVERALL: {'PASS' if self.passed else 'FAIL'}")
        return "\n".join(lines)


def main() -> int:
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    assert DATA_FILE.exists(), f"Data file missing: {DATA_FILE}"

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        raw_data = json.load(f)

    ua = FakeUserAgent()
    harness = TestHarness()

    # --------------------------- Schema checks ---------------------------
    harness.check("schema_has_browsers_key", lambda: assert_in("browsers", raw_data))
    harness.check(
        "edge_category_present",
        lambda: assert_in("edge", raw_data.get("browsers", {})),
    )
    harness.check(
        "edge_android_present",
        lambda: assert_in("edge_android", raw_data.get("browsers", {})),
    )
    harness.check(
        "edge_ios_present",
        lambda: assert_in("edge_ios", raw_data.get("browsers", {})),
    )
    harness.check(
        "edge_mac_present",
        lambda: assert_in("edge_mac", raw_data.get("browsers", {})),
    )

    # --------------------------- Version checks -------------------------
    def ensure_versions_modern(category: str, min_version_required: Tuple[int, ...] = (114,)) -> None:
        entries = raw_data["browsers"].get(category, [])
        assert entries, f"No entries found for {category}"
        for entry in entries:
            v = entry.get("version") or extract_version_from_ua(entry.get("ua", ""))
            vt = version_tuple(v)
            assert vt is not None, f"Could not parse version for {category}: {entry}"
            assert vt >= min_version_required, f"Version too old for {category}: {v} < {min_version_required}"

    harness.check("edge_versions_modern", lambda: ensure_versions_modern("edge", (114,)))
    harness.check("edge_android_versions_modern", lambda: ensure_versions_modern("edge_android", (114,)))
    harness.check("edge_ios_versions_modern", lambda: ensure_versions_modern("edge_ios", (114,)))
    harness.check("edge_mac_versions_modern", lambda: ensure_versions_modern("edge_mac", (114,)))

    # --------------------------- Metadata checks ------------------------
    REQUIRED_FIELDS = [
        "ua",
        "version",
        "major",
        "os",
        "device_type",
        "channel",
        "usage_pct",
        "last_seen",
    ]

    def ensure_metadata_fields(category: str) -> None:
        entries = raw_data["browsers"].get(category, [])
        assert entries, f"No entries found for {category}"
        for entry in entries:
            for field in REQUIRED_FIELDS:
                assert field in entry, f"Missing field '{field}' in {category} entry: {entry}"

    harness.check("edge_metadata_fields", lambda: ensure_metadata_fields("edge"))
    harness.check("edge_android_metadata_fields", lambda: ensure_metadata_fields("edge_android"))
    harness.check("edge_ios_metadata_fields", lambda: ensure_metadata_fields("edge_ios"))
    harness.check("edge_mac_metadata_fields", lambda: ensure_metadata_fields("edge_mac"))

    # --------------------------- FakeUserAgent API ----------------------
    harness.check(
        "_get_browser_list_returns_dicts",
        lambda: assert_all(isinstance(e, dict) for e in ua._get_browser_list("edge")),
    )

    harness.check(
        "_get_browser_list_as_strings",
        lambda: assert_all(isinstance(e, str) for e in ua._get_browser_list("edge", as_strings=True)),
    )

    harness.check(
        "edge_property_returns_string",
        lambda: assert_is_string(ua.edge) and assert_contains("Edg", ua.edge),
    )

    harness.check(
        "get_random_with_filters",
        lambda: assert_filtered_versions(ua, "edge", min_version="128"),
    )

    harness.check(
        "dev_channel_filter",
        lambda: assert_channel_filter(ua, "edge", channel="dev"),
    )

    harness.check(
        "mobile_variants_available",
        lambda: assert_all(
            len(ua._get_browser_list("edge_android")) > 0,
            len(ua._get_browser_list("edge_ios")) > 0,
        ),
    )

    # --------------------------- Backward compatibility -----------------
    # Ensure that we can still normalize legacy list-of-strings format by rehydrating a tiny sample
    harness.check(
        "legacy_format_normalization",
        lambda: assert_legacy_normalization(),
    )

    # --------------------------- Summarize & log ------------------------
    summary_text = harness.summary()
    with open(LOG_FILE, "w", encoding="utf-8") as logf:
        logf.write(summary_text)
    print(summary_text)

    return 0 if harness.passed else 1


# ------------------------- Assertion helpers ----------------------------

def assert_in(key: str, container: Any) -> None:
    assert key in container, f"Expected '{key}' in {container}"


def assert_all(*conditions: bool) -> None:
    assert all(conditions), f"One or more conditions failed: {conditions}"


def assert_is_string(val: Any) -> bool:
    assert isinstance(val, str) and val, f"Expected non-empty string, got {val!r}"
    return True


def assert_contains(substr: str, val: str) -> bool:
    assert substr in val, f"Expected '{substr}' in '{val}'"
    return True


def assert_filtered_versions(ua: FakeUserAgent, browser: str, min_version: str) -> None:
    filtered = ua._get_browser_list(browser, min_version=min_version)
    assert filtered, f"No filtered results for {browser} >= {min_version}"
    min_vt = version_tuple(min_version)
    for entry in filtered:
        vt = version_tuple(entry.get("version"))
        assert vt is not None, f"Unparseable version in filtered results: {entry}"
        assert vt >= min_vt, f"Filtered entry below min_version: {entry}"


def assert_channel_filter(ua: FakeUserAgent, browser: str, channel: str) -> None:
    filtered = ua._get_browser_list(browser, channel=channel)
    assert filtered, f"No entries for channel={channel}"
    for entry in filtered:
        assert entry.get("channel", "").lower() == channel.lower(), f"Mismatched channel in entry: {entry}"


def assert_legacy_normalization() -> None:
    legacy_data = {"edge": ["Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/70.0.3538.102 Safari/537.36 Edge/18.19582"]}
    from fake_useragent.fake import FakeUserAgent as FUA

    inst = FUA.__new__(FUA)
    inst.data_file = None  # not used
    inst.browsers_data = legacy_data
    inst.browsers = inst._normalize_data(legacy_data)
    entries = inst._get_browser_list("edge")
    assert entries and isinstance(entries[0], dict), "Legacy normalization failed"
    assert entries[0].get("ua"), "UA missing after normalization"


if __name__ == "__main__":
    sys.exit(main())
