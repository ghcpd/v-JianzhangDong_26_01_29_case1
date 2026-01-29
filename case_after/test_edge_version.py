"""Validation script for updated Edge browser data (AFTER FIX).

- Confirms Edge user agents are modern (>=114).
- Demonstrates the richer metadata schema (os, channel, usage_pct, etc.).
- Shows filtering capabilities via the updated `FakeUserAgent` API.
"""

import sys
import re
from pathlib import Path
from typing import Optional, Sequence

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from fake_useragent import FakeUserAgent


VERSION_REGEX = re.compile(r"(?:EdgA|EdgiOS|Edg|Edge)[/ ](\d+(?:\.\d+)*)")


def version_tuple(v: str) -> Optional[tuple]:
    if not v:
        return None
    parts = re.findall(r"\d+", v)
    try:
        return tuple(int(p) for p in parts)
    except ValueError:
        return None


def extract_edge_version(user_agent: str) -> Optional[str]:
    match = VERSION_REGEX.search(user_agent)
    return match.group(1) if match else None


def min_version(entries: Sequence[str], threshold: tuple) -> Optional[tuple]:
    _min = None
    for v in entries:
        vt = version_tuple(v)
        if vt is None:
            continue
        if _min is None or vt < _min:
            _min = vt
    return _min


def main():
    print("=" * 70)
    print("Testing Edge Browser Version (AFTER FIX)")
    print("=" * 70)

    ua = FakeUserAgent()

    # Get all Edge user agents (normalized entries with metadata)
    edge_entries = ua._get_browser_list("edge")

    assert isinstance(edge_entries, list), "Expected list of entries"
    assert all(isinstance(e, dict) for e in edge_entries), "Entries should be metadata dicts"

    print(f"\nTotal Edge user agents: {len(edge_entries)}")
    print("\nEdge versions found:")

    versions = []
    for entry in edge_entries:
        v = entry.get("version") or extract_edge_version(entry.get("ua", ""))
        if v:
            versions.append(v)
            print(f"  - Version {v}: {entry.get('ua','')[:90]}...")

    min_v = min_version(versions, (114,)) if versions else None
    max_v = max([version_tuple(v) for v in versions if version_tuple(v)], default=None)

    if versions:
        print(f"\n{'=' * 70}")
        print("VERSION SUMMARY:")
        print(f"  Oldest version tuple: {min([version_tuple(v) for v in versions if version_tuple(v)], default=None)}")
        print(f"  Newest version tuple: {max_v}")
        print(f"  Count: {len(versions)}")
        print(f"  All versions >= 114?: {all(version_tuple(v) >= (114,) for v in versions if version_tuple(v))}")
        print(f"{'=' * 70}")

    # Show metadata presence
    sample = edge_entries[0]
    print("\nSample metadata keys:")
    for key in ["ua", "version", "major", "os", "device_type", "channel", "usage_pct", "last_seen"]:
        print(f"  {key}: {sample.get(key)}")

    # Demonstrate filtering (e.g., stable desktop Edge >=128)
    filtered = ua._get_browser_list("edge", min_version="128", channel="stable", device_type="desktop")
    print(f"\nFiltered (Edge stable >=128 desktop) count: {len(filtered)}")
    if filtered:
        print(f"  Example: {filtered[0]['ua']}")

    # Test random edge property returns a UA string
    print(f"\nRandom Edge user agent:")
    print(f"  {ua.edge}")

    # Also show mobile variants exist
    edge_android = ua._get_browser_list("edge_android")
    edge_ios = ua._get_browser_list("edge_ios")
    print(f"\nEdge Android entries: {len(edge_android)}")
    print(f"Edge iOS entries: {len(edge_ios)}")


if __name__ == "__main__":
    main()
