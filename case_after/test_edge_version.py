"""Validation/demo for updated Edge browser data (post-fix)."""

import sys
import re
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from fake_useragent import FakeUserAgent


def extract_edge_version(user_agent: str):
    """Extract Edge version from user agent string (supports Edge/ and Edg* tokens)."""
    patterns = [r"Edge[/\s]([0-9]+\.[0-9]+)", r"Edg[a-zA-Z]*[/\s]([0-9]+\.[0-9]+)"]
    for pat in patterns:
        match = re.search(pat, user_agent)
        if match:
            try:
                return float(match.group(1))
            except ValueError:
                # If more segments present (e.g., 130.0.0.0), take first two segments
                parts = match.group(1).split('.')
                if len(parts) >= 2 and parts[0].isdigit() and parts[1].isdigit():
                    return float(f"{parts[0]}.{parts[1]}")
    return None


def main():
    print("=" * 70)
    print("Testing Edge Browser Version (AFTER FIX)")
    print("=" * 70)

    ua = FakeUserAgent()

    # Get all Edge entries (structured)
    edge_entries = ua.list_entries('edge')

    print(f"\nTotal Edge user agents: {len(edge_entries)}")
    print("\nEdge versions found:")

    versions = []
    for entry in edge_entries:
        agent = entry["ua"]
        version = extract_edge_version(agent)
        versions.append(version)
        print(
            f"  - Version {version}: {agent[:80]}... "
            f"(os={entry.get('os')}, channel={entry.get('channel')}, usage={entry.get('usage_percent')})"
        )

    if versions:
        print(f"\n{'=' * 70}")
        print("SUMMARY:")
        print(f"  Oldest version: {min(versions)}")
        print(f"  Newest version: {max(versions)}")
        print(f"  Average version: {sum(versions)/len(versions):.2f}")
        print(f"  All versions >= 114: {all(v >= 114 for v in versions)}")
        print("  Current Edge version (2026): ~130.x")
        print(f"{'=' * 70}")

    # Demonstrate filtering by OS, channel, version
    print("\nRandom Edge user agent (Windows, min_version=125):")
    print(f"  {ua.get_random('edge', os_family='Windows', min_version=125)}")

    print("\nRandom Edge user agent (mobile):")
    print(f"  {ua.get_random('edge', device_type='mobile')}")

    # Test property access
    print("\nRandom Edge user agent via property:")
    print(f"  {ua.edge}")


if __name__ == '__main__':
    main()
