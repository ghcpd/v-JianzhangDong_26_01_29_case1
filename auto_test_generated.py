"""Auto-generated verification for case_after changes.

Validates:
- case_before is not modified (Edge 18.x still present)
- case_after exists and includes updated Edge 114+ user agents
- browsers.json is restructured to include metadata (usage %, OS info, version)
- FakeUserAgent can load the new format and still return a UA string

Writes pass/fail + summary to logs/test_run.log.
"""

import json
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional, Tuple


@dataclass
class CheckResult:
    ok: bool
    name: str
    details: str = ""


def _extract_edge_major_version(user_agent: str) -> Optional[int]:
    m = re.search(r"(?:Edg|Edge)/(\d+)\.(\d+)", user_agent)
    if not m:
        return None
    try:
        return int(m.group(1))
    except ValueError:
        return None


def _load_json(path: Path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def run_checks(repo_root: Path) -> List[CheckResult]:
    results: List[CheckResult] = []

    case_before = repo_root / "case_before"
    case_after = repo_root / "case_after"

    # 1) Ensure case_after exists
    results.append(
        CheckResult(
            ok=case_after.exists() and case_after.is_dir(),
            name="case_after exists",
            details=str(case_after),
        )
    )

    # 2) Ensure case_before browsers.json still contains 18.19582
    before_browsers = case_before / "src" / "fake_useragent" / "data" / "browsers.json"
    try:
        before_text = before_browsers.read_text(encoding="utf-8")
        results.append(
            CheckResult(
                ok="18.19582" in before_text,
                name="case_before not modified (still Edge 18.19582)",
                details=f"Checked {before_browsers}",
            )
        )
    except Exception as e:  # pragma: no cover
        results.append(CheckResult(False, "read case_before browsers.json", str(e)))

    # 3) Validate case_after browsers.json schema + metadata
    after_browsers = case_after / "src" / "fake_useragent" / "data" / "browsers.json"
    try:
        data = _load_json(after_browsers)
    except Exception as e:
        results.append(CheckResult(False, "load case_after browsers.json", str(e)))
        return results

    has_schema_v2 = isinstance(data, dict) and data.get("schema_version") == 2 and "browsers" in data
    results.append(
        CheckResult(
            ok=has_schema_v2,
            name="browsers.json uses schema v2",
            details=f"schema_version={data.get('schema_version')}",
        )
    )

    edge_entries = []
    if isinstance(data, dict):
        browsers = data.get("browsers")
        if isinstance(browsers, dict):
            edge = browsers.get("edge")
            if isinstance(edge, dict):
                edge_entries = edge.get("entries") if isinstance(edge.get("entries"), list) else []

    results.append(
        CheckResult(
            ok=isinstance(edge_entries, list) and len(edge_entries) >= 1,
            name="edge entries present",
            details=f"count={len(edge_entries) if isinstance(edge_entries, list) else 'n/a'}",
        )
    )

    # Require metadata fields in at least one entry, and all entries must have UA + version
    metadata_ok = False
    all_versions_ok = True
    min_required_major = 114

    for entry in edge_entries:
        if not isinstance(entry, dict):
            all_versions_ok = False
            continue

        ua = entry.get("user_agent")
        version = entry.get("version")

        if not isinstance(ua, str) or not ua:
            all_versions_ok = False
            continue

        major = _extract_edge_major_version(ua)
        if major is None or major < min_required_major:
            all_versions_ok = False

        if isinstance(version, str) and version:
            # version string should start with the same major
            try:
                if int(version.split(".", 1)[0]) < min_required_major:
                    all_versions_ok = False
            except ValueError:
                all_versions_ok = False
        else:
            all_versions_ok = False

        os_info = entry.get("os")
        usage_pct = entry.get("usage_pct")
        if isinstance(os_info, dict) and isinstance(os_info.get("name"), str) and isinstance(usage_pct, (int, float)):
            metadata_ok = True

    results.append(
        CheckResult(
            ok=metadata_ok,
            name="entries include metadata (os + usage_pct)",
            details="Require at least one entry with os.name and numeric usage_pct",
        )
    )

    results.append(
        CheckResult(
            ok=all_versions_ok,
            name=f"all Edge versions are >= {min_required_major}",
            details="Validated via UA token and version field",
        )
    )

    # 4) Verify FakeUserAgent loads and returns a modern Edge UA
    try:
        sys.path.insert(0, str(case_after / "src"))
        from fake_useragent import FakeUserAgent  # type: ignore

        ua = FakeUserAgent()
        edge_ua = ua.edge
        edge_major = _extract_edge_major_version(edge_ua or "") if isinstance(edge_ua, str) else None

        results.append(
            CheckResult(
                ok=isinstance(edge_ua, str) and edge_major is not None and edge_major >= min_required_major,
                name="FakeUserAgent.edge returns modern UA",
                details=edge_ua if isinstance(edge_ua, str) else repr(edge_ua),
            )
        )

        # Ensure the new structured accessor exists and returns dict entries
        entries = ua.get_browser_entries("edge")
        structured_ok = (
            isinstance(entries, list)
            and len(entries) >= 1
            and isinstance(entries[0], dict)
            and "user_agent" in entries[0]
            and "version" in entries[0]
        )
        results.append(
            CheckResult(
                ok=structured_ok,
                name="FakeUserAgent.get_browser_entries provides metadata",
                details=f"type={type(entries).__name__}, count={len(entries) if isinstance(entries, list) else 'n/a'}",
            )
        )

    except Exception as e:
        results.append(CheckResult(False, "FakeUserAgent loads schema v2", str(e)))

    return results


def write_log(repo_root: Path, results: List[CheckResult]) -> Tuple[bool, Path]:
    logs_dir = repo_root / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    log_path = logs_dir / "test_run.log"

    passed = all(r.ok for r in results)

    lines = []
    lines.append(f"Test run: {datetime.now(timezone.utc).isoformat()}")
    lines.append(f"Overall: {'PASS' if passed else 'FAIL'}")
    lines.append("-")
    for r in results:
        status = "PASS" if r.ok else "FAIL"
        details = f" - {r.details}" if r.details else ""
        lines.append(f"[{status}] {r.name}{details}")

    log_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return passed, log_path


def main() -> int:
    repo_root = Path(__file__).resolve().parent
    results = run_checks(repo_root)
    passed, log_path = write_log(repo_root, results)

    # Also print a short summary to stdout for convenience
    print(f"Overall: {'PASS' if passed else 'FAIL'}")
    print(f"Log written to: {log_path}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
