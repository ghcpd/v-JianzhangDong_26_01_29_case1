"""Auto-generated tests for case_after modifications."""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from typing import List, Tuple


ROOT = Path(__file__).resolve().parent
CASE_AFTER = ROOT / "case_after"
BROWSERS_JSON = CASE_AFTER / "src" / "fake_useragent" / "data" / "browsers.json"
LOG_DIR = ROOT / "logs"
LOG_FILE = LOG_DIR / "test_run.log"


def write_log(lines: List[str]) -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    LOG_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")


def fail(lines: List[str], message: str) -> Tuple[bool, List[str]]:
    lines.append(f"FAIL: {message}")
    return False, lines


def pass_check(lines: List[str], message: str) -> List[str]:
    lines.append(f"PASS: {message}")
    return lines


def parse_major(version: str) -> int | None:
    match = re.match(r"(\d+)", version)
    if not match:
        return None
    return int(match.group(1))


def extract_version_from_ua(ua: str) -> str | None:
    match = re.search(r"Edg/(\d+\.\d+\.\d+\.\d+)", ua)
    if match:
        return match.group(1)
    match = re.search(r"Edge/(\d+\.\d+)", ua)
    if match:
        return match.group(1)
    return None


def run_checks() -> Tuple[bool, List[str]]:
    lines: List[str] = []

    if not CASE_AFTER.exists():
        return fail(lines, "case_after directory does not exist")

    if not BROWSERS_JSON.exists():
        return fail(lines, "case_after browsers.json is missing")

    try:
        data = json.loads(BROWSERS_JSON.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        return fail(lines, f"Failed to parse browsers.json: {exc}")

    if "edge" not in data:
        return fail(lines, "browsers.json does not contain 'edge' key")

    edge_entries = data["edge"]
    if not isinstance(edge_entries, list) or not edge_entries:
        return fail(lines, "'edge' entry is not a non-empty list")

    if not isinstance(edge_entries[0], dict):
        return fail(lines, "'edge' entries are not structured objects with metadata")

    required_keys = {"ua", "version", "os", "usage_percent"}
    min_major = None

    for index, entry in enumerate(edge_entries):
        if not isinstance(entry, dict):
            return fail(lines, f"edge entry {index} is not an object")

        missing = required_keys - set(entry.keys())
        if missing:
            return fail(lines, f"edge entry {index} missing keys: {sorted(missing)}")

        ua = entry.get("ua")
        version = entry.get("version")
        if not isinstance(ua, str) or not ua:
            return fail(lines, f"edge entry {index} has invalid 'ua'")
        if not isinstance(version, str) or not version:
            return fail(lines, f"edge entry {index} has invalid 'version'")

        major = parse_major(version)
        if major is None:
            return fail(lines, f"edge entry {index} has unparseable version '{version}'")

        if min_major is None or major < min_major:
            min_major = major

        ua_version = extract_version_from_ua(ua)
        if ua_version:
            ua_major = parse_major(ua_version)
            if ua_major is not None and ua_major < 114:
                return fail(lines, f"edge entry {index} UA version is below 114")

    if min_major is None or min_major < 114:
        return fail(lines, "Edge version data includes versions below 114")

    lines = pass_check(lines, "Edge metadata entries are structured with required fields")
    lines = pass_check(lines, "Edge versions are 114+ in metadata and UA strings")

    sys.path.insert(0, str(CASE_AFTER / "src"))
    try:
        from fake_useragent import FakeUserAgent  # type: ignore

        ua = FakeUserAgent()
        edge_ua = ua.edge
        if not isinstance(edge_ua, str) or not edge_ua:
            return fail(lines, "FakeUserAgent.edge did not return a UA string")

        edge_list = ua._get_browser_list("edge")
        if not isinstance(edge_list, list) or not edge_list:
            return fail(lines, "_get_browser_list('edge') did not return a non-empty list")

        if not all(isinstance(item, str) for item in edge_list):
            return fail(lines, "_get_browser_list('edge') did not return UA strings")

        if not any(edge_ua == item for item in edge_list):
            return fail(lines, "FakeUserAgent.edge returned UA not in browser list")

        lines = pass_check(lines, "FakeUserAgent remains compatible with metadata schema")
    except Exception as exc:  # noqa: BLE001
        return fail(lines, f"Failed FakeUserAgent compatibility check: {exc}")

    return True, lines


def main() -> None:
    ok, lines = run_checks()
    status = "PASS" if ok else "FAIL"
    lines.insert(0, f"RESULT: {status}")
    write_log(lines)

    print("\n".join(lines))
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
