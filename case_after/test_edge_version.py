"""Test to demonstrate the outdated Edge browser version issue."""

import sys
import re
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from fake_useragent import FakeUserAgent


def extract_edge_version(user_agent):
    """Extract Edge version from user agent string."""
    match = re.search(r'Edge[/\s](\d+\.\d+)', user_agent)
    if match:
        return float(match.group(1))
    # Try Edg/ format (newer Edge)
    match = re.search(r'Edg[/\s](\d+\.\d+)', user_agent)
    if match:
        return float(match.group(1))
    return None


def main():
    print("=" * 70)
    print("Testing Edge Browser Version (AFTER FIX)")
    print("=" * 70)
    
    ua = FakeUserAgent()
    
    # Get all Edge user agents
    edge_agents = ua._get_browser_list('edge')
    
    print(f"\nTotal Edge user agents: {len(edge_agents)}")
    print("\nEdge versions found:")
    
    versions = []
    for agent in edge_agents:
        version = extract_edge_version(agent)
        if version:
            versions.append(version)
            print(f"  - Version {version}: {agent[:80]}...")
    
    if versions:
        min_v = min(versions)
        max_v = max(versions)
        avg_v = sum(versions) / len(versions)
        print(f"\nSummary:")
        print(f"  Oldest version: {min_v}")
        print(f"  Newest version: {max_v}")
        print(f"  Average version: {avg_v:.2f}")

        if min_v >= 114:
            print(f"\nPASS: Edge versions are modern (>= 114)")
        else:
            print(f"\nFAIL: Found Edge version below 114")
    
    # Test random edge property
    print(f"\nRandom Edge user agent:")
    print(f"  {ua.edge}")


if __name__ == '__main__':
    main()
