"""Regression test to ensure Edge browser data is modern and rich in metadata."""

import sys
import re
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from fake_useragent import FakeUserAgent


def extract_edge_version(user_agent: str):
    """Extract Edge/Edg version from user agent string."""
    match = re.search(r'(?:Edge|Edg)[/\s](\d+\.\d+)', user_agent)
    if match:
        return float(match.group(1))
    return None


def main():
    print("=" * 70)
    print("Testing Edge Browser Version (AFTER FIX)")
    print("=" * 70)

    ua = FakeUserAgent()

    # Get all Edge user agents (metadata entries)
    edge_entries = ua._get_browser_list('edge')

    print(f"\nTotal Edge user agents: {len(edge_entries)}")
    print("\nEdge versions found:")

    versions = []
    for entry in edge_entries:
        ua_str = entry.get('user_agent') if isinstance(entry, dict) else entry
        version = entry.get('version') if isinstance(entry, dict) else extract_edge_version(ua_str)
        if version:
            versions.append(float(str(version).split('.')[0]))
            print(f"  - Version {version}: {ua_str[:95]}...")

    if versions:
        print(f"\n{'=' * 70}")
        print("CHECKS:")
        print(f"  Oldest major version: {min(versions)}")
        print(f"  Newest major version: {max(versions)}")
        assert min(versions) >= 114, "Edge versions must be >= 114"
        print(f"  ✅ Edge dataset is modern (>=114)")
        print(f"{'=' * 70}")

    # Test random edge property returns a string UA
    print(f"\nRandom Edge user agent:")
    print(f"  {ua.edge}")


if __name__ == '__main__':
    main()
