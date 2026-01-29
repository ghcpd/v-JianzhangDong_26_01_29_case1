"""Automated verification for case_after.

- Confirms Edge data is modern (>=114)
- Confirms browsers.json uses metadata-rich entries (not plain strings)
- Confirms FakeUserAgent supports filtering and returns strings by default
- Writes summary to logs/test_run.log
"""

import json
import re
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).parent
LOG_DIR = ROOT / 'logs'
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / 'test_run.log'
DATA_FILE = ROOT / 'src' / 'fake_useragent' / 'data' / 'browsers.json'

REQUIRED_FIELDS = {"browser", "user_agent", "version", "os", "usage_percent"}


def major(v: str) -> int:
    try:
        return int(str(v).split('.')[0])
    except Exception:
        return -1


def is_number(x) -> bool:
    try:
        float(x)
        return True
    except Exception:
        return False


def assert_condition(cond, msg: str):
    if not cond:
        raise AssertionError(msg)


def extract_edge_major(ua: str) -> int:
    m = re.search(r'(?:Edg|Edge)/(\d+)', ua)
    return int(m.group(1)) if m else -1


def run_checks():
    results = []

    # Load data
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)

    assert_condition(isinstance(data, dict), "browsers.json must be a dict")
    assert_condition('edge' in data, "browsers.json must contain 'edge' key")

    # Ensure entries are metadata dicts and include required fields
    for browser, entries in data.items():
        assert_condition(isinstance(entries, list), f"{browser} entries must be a list")
        for e in entries:
            assert_condition(isinstance(e, dict), f"Entry for {browser} must be dict, got {type(e)}")
            missing = REQUIRED_FIELDS - e.keys()
            assert_condition(not missing, f"Entry for {browser} missing fields: {missing}")
            assert_condition(is_number(e['usage_percent']), f"usage_percent must be numeric for {browser}")
    results.append("All entries are dicts with required metadata")

    # Edge versions must be modern
    edge_versions = [major(e.get('version')) for e in data['edge'] if e.get('version')]
    assert_condition(edge_versions and min(edge_versions) >= 114, "Edge versions must be >=114")
    results.append(f"Edge versions OK (min={min(edge_versions)})")

    # FakeUserAgent API checks
    sys.path.insert(0, str(ROOT / 'src'))
    from fake_useragent import FakeUserAgent

    ua = FakeUserAgent(data_file=DATA_FILE)

    # ua.edge returns string
    edge_ua = ua.edge
    assert_condition(isinstance(edge_ua, str), "ua.edge must return a string")
    assert_condition(extract_edge_major(edge_ua) >= 114, "ua.edge string must include Edge/Edg >=114")
    results.append("ua.edge returns modern Edge UA string")

    # Filtering by version
    edge_ua_120 = ua.random('edge', min_version='120')
    assert_condition(edge_ua_120 is None or isinstance(edge_ua_120, str), "ua.random should return string by default")
    if edge_ua_120:
        assert_condition(extract_edge_major(edge_ua_120) >= 120, "Filtered Edge UA must be >=120")
    results.append("ua.random with min_version works")

    # Filtering returns metadata when requested
    edge_entries = ua.random('edge', min_version='120', include_metadata=True)
    assert_condition(isinstance(edge_entries, dict), "include_metadata=True must return dict")
    assert_condition(REQUIRED_FIELDS - edge_entries.keys() == set(), "metadata dict must include required fields")
    results.append("ua.random(include_metadata=True) returns metadata entry")

    # list(include_metadata=True)
    meta_list = ua.list('edge', include_metadata=True)
    assert_condition(meta_list and isinstance(meta_list[0], dict), "ua.list(include_metadata=True) returns dict entries")
    results.append("ua.list(include_metadata=True) works")

    return True, results


def main():
    try:
        passed, results = run_checks()
    except Exception as exc:
        passed = False
        results = [f"FAIL: {exc}", traceback.format_exc()]

    summary = ("PASS" if passed else "FAIL") + " - " + "; ".join(results)
    LOG_FILE.write_text(summary, encoding='utf-8')
    print(summary)
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
