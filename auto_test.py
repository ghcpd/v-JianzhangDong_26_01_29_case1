"""
Automated test script to validate Edge browser version updates.
This script checks if the Edge browser versions in browsers.json are current.
"""

import sys
import json
import re
from pathlib import Path
from typing import List, Dict, Any, Tuple


# Edge version thresholds for vulnerability classification
EDGE_VERSION_THRESHOLDS = {
    'critical': 80.0,  # Versions below 80 are legacy EdgeHTML (pre-2020)
    'high': 100.0,     # Versions below 100 are significantly outdated (pre-2022)
    'medium': 110.0,   # Versions below 110 need updating (pre-2023)
}

# Current year reference for determining if versions are current
CURRENT_YEAR = 2026
ACCEPTABLE_VERSION = 110.0  # Minimum acceptable version as of 2023+


class EdgeVersionValidator:
    """Validator for Edge browser versions in browsers.json."""
    
    def __init__(self, case_path: str):
        """
        Initialize validator with the case directory path.
        
        Args:
            case_path: Path to case_before or case_after directory
        """
        self.case_path = Path(case_path)
        self.browsers_json = self.case_path / 'src' / 'fake_useragent' / 'data' / 'browsers.json'
        self.vulnerabilities = []
        
    def validate(self) -> Tuple[bool, List[Dict[str, Any]]]:
        """
        Validate Edge browser versions in the data file.
        
        Returns:
            Tuple of (is_valid, list_of_vulnerabilities)
        """
        if not self.browsers_json.exists():
            return False, [{
                'id': 1,
                'file': str(self.browsers_json.relative_to(self.case_path)),
                'line_numbers': [0],
                'original': 'File not found',
                'updated': 'N/A',
                'fix_explanation': f'browsers.json file does not exist at expected location: {self.browsers_json}',
                'severity': 'critical'
            }]
        
        # Try to parse as both JSON formats (array vs JSONL)
        edge_entries = self._load_edge_data()
        
        if not edge_entries:
            return False, [{
                'id': 1,
                'file': str(self.browsers_json.relative_to(self.case_path)),
                'line_numbers': [0],
                'original': 'No Edge data found',
                'updated': 'N/A',
                'fix_explanation': 'No Edge browser user agents found in browsers.json',
                'severity': 'critical'
            }]
        
        # Analyze Edge versions
        vulnerabilities = self._analyze_versions(edge_entries)
        
        return len(vulnerabilities) == 0, vulnerabilities
    
    def _load_edge_data(self) -> List[Dict[str, Any]]:
        """
        Load Edge browser data from browsers.json.
        Supports both old format (JSON array) and new format (JSONL).
        
        Returns:
            List of Edge entries with metadata
        """
        edge_entries = []
        
        try:
            with open(self.browsers_json, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                
                # Try JSONL format (new format)
                if content.startswith('{'):
                    line_num = 0
                    for line in content.split('\n'):
                        line_num += 1
                        if line.strip():
                            try:
                                entry = json.loads(line)
                                if entry.get('browser') == 'edge':
                                    entry['_line_number'] = line_num
                                    entry['_raw_line'] = line.strip()
                                    edge_entries.append(entry)
                            except json.JSONDecodeError:
                                continue
                
                # Try old JSON array format
                else:
                    data = json.loads(content)
                    if 'edge' in data and isinstance(data['edge'], list):
                        for idx, user_agent in enumerate(data['edge'], 1):
                            version = self._extract_version(user_agent)
                            edge_entries.append({
                                'useragent': user_agent,
                                'version': version,
                                '_line_number': 1,  # In array format, all on one logical line
                                '_raw_line': f'"edge": ["{user_agent}", ...]',
                                '_is_array_format': True
                            })
        
        except Exception as e:
            print(f"Error loading browsers.json: {e}", file=sys.stderr)
        
        return edge_entries
    
    def _extract_version(self, user_agent: str) -> float:
        """
        Extract Edge version number from user agent string.
        
        Args:
            user_agent: User agent string
            
        Returns:
            Edge version as float, or 0.0 if not found
        """
        # Try Edge/ format (old Edge)
        match = re.search(r'Edge[/\s](\d+)\.(\d+)', user_agent)
        if match:
            return float(f"{match.group(1)}.{match.group(2)}")
        
        # Try Edg/ format (Chromium-based Edge)
        match = re.search(r'Edg[/\s](\d+)\.(\d+)', user_agent)
        if match:
            return float(f"{match.group(1)}.{match.group(2)}")
        
        return 0.0
    
    def _analyze_versions(self, edge_entries: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Analyze Edge versions and identify vulnerabilities.
        
        Args:
            edge_entries: List of Edge browser entries
            
        Returns:
            List of vulnerability details
        """
        vulnerabilities = []
        vuln_id = 1
        
        # Group by version for reporting
        version_groups = {}
        for entry in edge_entries:
            version = entry.get('version', 0.0)
            if version not in version_groups:
                version_groups[version] = []
            version_groups[version].append(entry)
        
        # Check each version
        for version, entries in sorted(version_groups.items()):
            severity = self._get_severity(version)
            
            if severity:  # If there's a vulnerability
                # Collect all line numbers and user agents for this version
                line_numbers = [e.get('_line_number', 0) for e in entries]
                user_agents = [e.get('useragent', 'N/A') for e in entries]
                
                # Get first entry for sample
                first_entry = entries[0]
                is_array_format = first_entry.get('_is_array_format', False)
                
                # Create vulnerability entry
                if is_array_format:
                    original_text = f'Edge version {version} (EdgeHTML legacy)'
                    fix_explanation = (
                        f'Edge browser version {version} is severely outdated. '
                        f'Edge versions below {EDGE_VERSION_THRESHOLDS["critical"]} are legacy EdgeHTML-based browsers '
                        f'from before 2020 and are no longer supported. '
                        f'Update to Chromium-based Edge version {ACCEPTABLE_VERSION}+ or later. '
                        f'Found {len(entries)} user agent(s) with this version.'
                    )
                else:
                    original_text = first_entry.get('_raw_line', f'Edge version {version}')[:100]
                    fix_explanation = (
                        f'Edge browser version {version} is outdated. '
                        f'Current Edge versions as of 2023-2026 are 110+. '
                        f'Update browsers.json with recent Edge user agents (version {ACCEPTABLE_VERSION}+ or higher). '
                        f'Found {len(entries)} entry/entries with this version.'
                    )
                
                vulnerabilities.append({
                    'id': vuln_id,
                    'file': str(self.browsers_json.relative_to(self.case_path)),
                    'line_numbers': sorted(set(line_numbers)),
                    'original': original_text,
                    'updated': f'Edge version {ACCEPTABLE_VERSION}+ (Chromium-based, 2023+)',
                    'fix_explanation': fix_explanation,
                    'severity': severity,
                    'version_found': version,
                    'count': len(entries)
                })
                vuln_id += 1
        
        return vulnerabilities
    
    def _get_severity(self, version: float) -> str:
        """
        Determine severity level based on Edge version.
        
        Args:
            version: Edge version number
            
        Returns:
            Severity level: 'critical', 'high', 'medium', or empty string if acceptable
        """
        if version < EDGE_VERSION_THRESHOLDS['critical']:
            return 'critical'
        elif version < EDGE_VERSION_THRESHOLDS['high']:
            return 'high'
        elif version < EDGE_VERSION_THRESHOLDS['medium']:
            return 'medium'
        else:
            return ''  # Acceptable version


def generate_report(vulnerabilities: List[Dict[str, Any]], output_path: Path) -> None:
    """
    Generate JSON report of vulnerabilities.
    
    Args:
        vulnerabilities: List of vulnerability details
        output_path: Path to write report.json
    """
    # Count by severity
    severity_counts = {
        'critical': 0,
        'high': 0,
        'medium': 0,
        'low': 0
    }
    
    for vuln in vulnerabilities:
        severity = vuln.get('severity', 'low')
        if severity in severity_counts:
            severity_counts[severity] += 1
    
    # Prepare details (remove internal fields)
    details = []
    for vuln in vulnerabilities:
        detail = {
            'id': vuln['id'],
            'file': vuln['file'],
            'line_numbers': vuln['line_numbers'],
            'original': vuln['original'],
            'updated': vuln['updated'],
            'fix_explanation': vuln['fix_explanation']
        }
        details.append(detail)
    
    # Create report
    report = {
        'summary': {
            'total_vulnerabilities': len(vulnerabilities),
            'critical': severity_counts['critical'],
            'high': severity_counts['high'],
            'medium': severity_counts['medium'],
            'low': severity_counts['low']
        },
        'details': details
    }
    
    # Write report
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"\nReport generated: {output_path}")


def main():
    """Main execution function."""
    if len(sys.argv) < 2:
        print("Usage: python auto_test.py <case_before|case_after>")
        print("\nExample:")
        print("  python auto_test.py case_after")
        print("  python auto_test.py case_before")
        sys.exit(1)
    
    case_path = sys.argv[1]
    
    print("=" * 70)
    print("Edge Browser Version Validation Test")
    print("=" * 70)
    print(f"Testing: {case_path}")
    print()
    
    # Validate
    validator = EdgeVersionValidator(case_path)
    is_valid, vulnerabilities = validator.validate()
    
    # Generate report in script directory
    script_dir = Path(__file__).parent
    report_path = script_dir / 'report.json'
    generate_report(vulnerabilities, report_path)
    
    # Print summary
    print("\n" + "=" * 70)
    print("Test Results Summary")
    print("=" * 70)
    
    if is_valid:
        print("✓ PASSED: No outdated Edge browser versions detected")
        print(f"✓ All Edge versions meet the minimum requirement ({ACCEPTABLE_VERSION}+)")
    else:
        print("✗ FAILED: Outdated Edge browser versions detected")
        print(f"\nTotal vulnerabilities found: {len(vulnerabilities)}")
        
        # Group and display by severity
        by_severity = {}
        for vuln in vulnerabilities:
            severity = vuln.get('severity', 'low')
            if severity not in by_severity:
                by_severity[severity] = []
            by_severity[severity].append(vuln)
        
        for severity in ['critical', 'high', 'medium', 'low']:
            if severity in by_severity:
                count = len(by_severity[severity])
                print(f"  - {severity.upper()}: {count}")
                for vuln in by_severity[severity]:
                    version = vuln.get('version_found', 'unknown')
                    count_str = f" ({vuln.get('count', 1)} occurrences)" if vuln.get('count', 1) > 1 else ""
                    print(f"      Edge version {version}{count_str}")
    
    print("=" * 70)
    print()
    
    # Exit with appropriate code
    sys.exit(0 if is_valid else 1)


if __name__ == '__main__':
    main()
