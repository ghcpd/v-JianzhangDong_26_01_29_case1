"""
Auto-generated verification script for case_after.

Validates that Edge browser data is modern and structured with metadata,
and that FakeUserAgent supports filtering and random selection accordingly.

Writes results to logs/test_run.log (creates logs/ if needed).
"""

import json
import re
import sys
from pathlib import Path
from datetime import datetime, UTC
from typing import List, Dict, Any

# Ensure we import from case_after/src
BASE_DIR = Path(__file__).parent
SRC_DIR = BASE_DIR / "src"
sys.path.insert(0, str(SRC_DIR))

from fake_useragent import FakeUserAgent  # noqa: E402


LOG_DIR = BASE_DIR / "logs"
LOG_FILE = LOG_DIR / "test_run.log"
BROWSERS_JSON = SRC_DIR / "fake_useragent" / "data" / "browsers.json"


class VerificationError(Exception):
    pass


def log(msg: str):
    print(msg)
    LOG_LINES.append(msg)


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def extract_edge_version(user_agent: str):
    """Extract Edge version (float) from UA string supporting Edge/ and Edg* tokens."""
    patterns = [r"Edge[/\s]([0-9]+\.[0-9]+)", r"Edg[a-zA-Z]*[/\s]([0-9]+\.[0-9]+)"]
    for pat in patterns:
        m = re.search(pat, user_agent)
        if m:
            val = m.group(1)
            try:
                return float(val)
            except ValueError:
                parts = val.split('.')
                if len(parts) >= 2 and parts[0].isdigit() and parts[1].isdigit():
                    return float(f"{parts[0]}.{parts[1]}")
    return None


def assert_true(condition: bool, message: str):
    if not condition:
        raise VerificationError(message)


def verify_browsers_json_structure(data: Dict[str, Any]):
    log("- Checking browsers.json structure and schema version...")
    assert_true(isinstance(data, dict), "browsers.json must be a JSON object")
    meta = data.get("_meta", {}) if isinstance(data, dict) else {}
    schema_version = meta.get("schema_version") or data.get("schema_version")
    assert_true(schema_version == "2.0", f"Expected schema_version '2.0', got '{schema_version}'")
    assert_true("edge" in data or ("browsers" in data and "edge" in data.get("browsers", {})), "Edge key not found in data")


def collect_edge_entries(data: Dict[str, Any]) -> List[Dict[str, Any]]:
    browser_map = data.get("browsers") if "browsers" in data else data
    entries = browser_map.get("edge", []) if isinstance(browser_map, dict) else []
    assert_true(entries, "Edge entries list is empty")
    # Ensure at least one entry is dict with 'ua'
    assert_true(any(isinstance(e, dict) for e in entries), "Edge data must include structured dict entries")
    return entries


def verify_edge_versions(entries: List[Dict[str, Any]]):
    log("- Validating Edge versions are modern (>=114)...")
    versions = []
    for e in entries:
        ua = e.get("ua") if isinstance(e, dict) else str(e)
        v = e.get("major_version") if isinstance(e, dict) else None
        v = v if v is not None else (extract_edge_version(ua) if ua else None)
        if v is not None:
            versions.append(float(v))
    assert_true(versions, "No Edge versions could be parsed")
    assert_true(min(versions) >= 114, f"Found outdated Edge version {min(versions)} < 114")
    assert_true(max(versions) >= 129, f"Expected at least a 129+ Edge entry, got max {max(versions)}")


def verify_metadata_fields(entries: List[Dict[str, Any]]):
    log("- Checking required metadata fields on structured entries...")
    required_fields = ["ua", "version", "major_version"]
    optional_fields = ["os", "os_family", "device_type", "channel", "usage_percent", "engine", "engine_version", "arch", "last_seen", "source"]
    for e in entries:
        if not isinstance(e, dict):
            continue
        for rf in required_fields:
            assert_true(rf in e and e[rf], f"Entry missing required field '{rf}': {e}")
        # At least some metadata should be present
        assert_true(any(e.get(of) is not None for of in optional_fields), f"Entry missing all optional metadata: {e}")
    # Ensure we have diversity by OS/device/channel
    os_families = {e.get("os_family") for e in entries if isinstance(e, dict) and e.get("os_family")}
    device_types = {e.get("device_type") for e in entries if isinstance(e, dict) and e.get("device_type")}
    channels = {e.get("channel") for e in entries if isinstance(e, dict) and e.get("channel")}
    assert_true("Windows" in os_families, "Expected a Windows Edge entry")
    assert_true("Android" in os_families or "iOS" in os_families, "Expected a mobile OS Edge entry")
    assert_true("mobile" in device_types, "Expected a mobile device_type entry")
    assert_true("beta" in channels or "dev" in channels or "stable" in channels, "Expected channel metadata to include known channels")


def verify_fake_useragent_filters():
    log("- Validating FakeUserAgent filtering capabilities...")
    ua = FakeUserAgent()
    # Windows, min_version 125
    win_ua = ua.get_random('edge', os_family='Windows', min_version=125)
    assert_true('Edg' in win_ua or 'Edge' in win_ua, "Windows filtered UA does not look like Edge")
    # Mobile
    mobile_ua = ua.get_random('edge', device_type='mobile')
    assert_true('EdgA/' in mobile_ua or 'EdgiOS/' in mobile_ua, "Mobile filtered UA does not look like Edge mobile")
    # Channel filter (if available)
    try:
        beta_ua = ua.get_random('edge', channel='beta')
        assert_true('Edg/' in beta_ua, "Beta channel UA missing Edg/")
    except LookupError:
        log("  (beta channel not found; skipping beta check)")
    # list_user_agents returns list of strings
    win_list = ua.list_user_agents('edge', os_family='Windows')
    assert_true(isinstance(win_list, list) and all(isinstance(x, str) for x in win_list), "list_user_agents should return list of strings")
    # list_entries returns dict entries
    entries = ua.list_entries('edge', os_family='Windows')
    assert_true(entries and isinstance(entries[0], dict), "list_entries should return dict entries")


def main():
    global LOG_LINES
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    LOG_LINES = []

    started_at = datetime.now(UTC).isoformat()
    log(f"Test run started at {started_at}")

    try:
        data = load_json(BROWSERS_JSON)
        verify_browsers_json_structure(data)
        edge_entries = collect_edge_entries(data)
        verify_edge_versions(edge_entries)
        verify_metadata_fields(edge_entries)
        verify_fake_useragent_filters()
        status = "PASS"
        log("\n✅ All verification checks passed.")
        exit_code = 0
    except Exception as e:
        status = "FAIL"
        log(f"\n❌ Verification failed: {e}")
        exit_code = 1

    finished_at = datetime.now(UTC).isoformat()
    log(f"Test run finished at {finished_at}")
    log(f"STATUS: {status}")

    # Write log file
    with LOG_FILE.open("w", encoding="utf-8") as f:
        for line in LOG_LINES:
            f.write(line + "\n")

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
