#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Automated test script to verify Edge browser version update fix.
This script checks if the outdated Edge browser versions (18.x) have been updated to modern versions (114.x+).

Usage:
    python auto_test.py case_after   # Should pass - no vulnerabilities
    python auto_test.py case_before  # Should fail - detect outdated Edge versions
"""

import json
import os
import re
import sys
from typing import List, Dict, Any, Tuple


class EdgeVersionValidator:
    """Validates Edge browser versions in browsers.json"""
    
    # Edge versions below 100 are considered outdated (released before 2022)
    OUTDATED_THRESHOLD = 100.0
    # Edge 18.x was released in 2018-2019 and is the specific issue mentioned
    CRITICAL_OUTDATED_VERSIONS = ["18.19582", "18.19577", "18.17720"]
    
    def __init__(self, test_dir: str):
        self.test_dir = test_dir
        self.browsers_json_path = os.path.join(test_dir, "browsers.json")
        self.vulnerabilities = []
        self.total_edge_entries = 0
        self.outdated_edge_entries = 0
        
    def run_validation(self) -> Tuple[bool, List[Dict[str, Any]]]:
        """
        Run validation on browsers.json file.
        Returns: (is_valid, vulnerabilities_list)
        """
        if not os.path.exists(self.browsers_json_path):
            self.vulnerabilities.append({
                "id": 1,
                "file": "browsers.json",
                "line_numbers": [1],
                "original": "File not found",
                "updated": "File should exist with browser data",
                "fix_explanation": "The browsers.json file is missing. This file should contain browser user agent data.",
                "severity": "critical"
            })
            return False, self.vulnerabilities
        
        # Try to parse the file
        try:
            with open(self.browsers_json_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
            
            # Detect format: JSON object or JSONL
            if content.startswith('{') and '"edge"' in content and not content.startswith('{"percent"'):
                # Old format: single JSON object with browser arrays
                self._validate_old_format(content)
            else:
                # New format: JSONL with metadata objects
                self._validate_new_format(content)
                
        except Exception as e:
            self.vulnerabilities.append({
                "id": 1,
                "file": "browsers.json",
                "line_numbers": [1],
                "original": f"Error parsing file: {str(e)}",
                "updated": "File should be valid JSON or JSONL format",
                "fix_explanation": f"Failed to parse browsers.json: {str(e)}",
                "severity": "critical"
            })
            return False, self.vulnerabilities
        
        is_valid = len(self.vulnerabilities) == 0
        return is_valid, self.vulnerabilities
    
    def _validate_old_format(self, content: str):
        """Validate old format: {"edge": [...], "chrome": [...], ...}"""
        try:
            data = json.loads(content)
            
            if "edge" not in data:
                self.vulnerabilities.append({
                    "id": 1,
                    "file": "browsers.json",
                    "line_numbers": [1],
                    "original": "No 'edge' key found in data",
                    "updated": "Should contain 'edge' browser data",
                    "fix_explanation": "The browsers.json file should contain Edge browser user agent data.",
                    "severity": "high"
                })
                return
            
            edge_entries = data["edge"]
            if not isinstance(edge_entries, list):
                self.vulnerabilities.append({
                    "id": 1,
                    "file": "browsers.json",
                    "line_numbers": [1],
                    "original": "'edge' value is not a list",
                    "updated": "Should be a list of user agent strings",
                    "fix_explanation": "The 'edge' key should contain a list of user agent strings.",
                    "severity": "high"
                })
                return
            
            self.total_edge_entries = len(edge_entries)
            
            # Check each Edge entry for outdated versions
            for idx, user_agent in enumerate(edge_entries):
                edge_version = self._extract_edge_version(user_agent)
                if edge_version:
                    version_num = self._parse_version_number(edge_version)
                    
                    # Check if this is a critically outdated version
                    if edge_version in self.CRITICAL_OUTDATED_VERSIONS:
                        self.outdated_edge_entries += 1
                        self.vulnerabilities.append({
                            "id": len(self.vulnerabilities) + 1,
                            "file": "browsers.json",
                            "line_numbers": [5 + idx],  # Approximate line number
                            "original": f"Edge/{edge_version} (critically outdated)",
                            "updated": f"Edge/114.0 or Edge/115.0 (modern versions)",
                            "fix_explanation": f"Edge version {edge_version} is from 2018-2019 and is severely outdated. Modern Edge versions are 114.0+ (released in 2023). Update the browsers.json file with current Edge user agent strings from https://www.useragentstring.com/",
                            "severity": "critical"
                        })
                    elif version_num and version_num < self.OUTDATED_THRESHOLD:
                        self.outdated_edge_entries += 1
                        self.vulnerabilities.append({
                            "id": len(self.vulnerabilities) + 1,
                            "file": "browsers.json",
                            "line_numbers": [5 + idx],
                            "original": f"Edge/{edge_version} (outdated)",
                            "updated": f"Edge/114.0 or newer",
                            "fix_explanation": f"Edge version {edge_version} is outdated (below version 100). Update to Edge 114.0 or newer versions with enhanced metadata format.",
                            "severity": "high"
                        })
                        
        except json.JSONDecodeError as e:
            self.vulnerabilities.append({
                "id": 1,
                "file": "browsers.json",
                "line_numbers": [1],
                "original": f"Invalid JSON: {str(e)}",
                "updated": "Valid JSON format",
                "fix_explanation": f"The browsers.json file contains invalid JSON: {str(e)}",
                "severity": "critical"
            })
    
    def _validate_new_format(self, content: str):
        """Validate new format: JSONL with metadata objects"""
        lines = content.strip().split('\n')
        edge_count = 0
        outdated_count = 0
        
        for line_num, line in enumerate(lines, start=1):
            if not line.strip():
                continue
                
            try:
                obj = json.loads(line)
                
                # Check if this is an edge entry
                if obj.get("browser") == "edge":
                    edge_count += 1
                    version = obj.get("version")
                    useragent = obj.get("useragent", "")
                    
                    if version is None:
                        self.vulnerabilities.append({
                            "id": len(self.vulnerabilities) + 1,
                            "file": "browsers.json",
                            "line_numbers": [line_num],
                            "original": "Missing 'version' field in edge entry",
                            "updated": "Should include 'version' field with Edge version number",
                            "fix_explanation": "Edge browser entries should include version metadata.",
                            "severity": "medium"
                        })
                        continue
                    
                    # Check if version is outdated
                    if version < self.OUTDATED_THRESHOLD:
                        outdated_count += 1
                        edge_version_str = self._extract_edge_version(useragent)
                        
                        severity = "critical" if str(version).startswith("18.") else "high"
                        
                        self.vulnerabilities.append({
                            "id": len(self.vulnerabilities) + 1,
                            "file": "browsers.json",
                            "line_numbers": [line_num],
                            "original": f"Edge version {version} (outdated)",
                            "updated": f"Edge version 114.0 or newer",
                            "fix_explanation": f"Edge version {version} is outdated. Update to modern Edge versions (114.0+) released in 2023.",
                            "severity": severity
                        })
                        
            except json.JSONDecodeError:
                self.vulnerabilities.append({
                    "id": len(self.vulnerabilities) + 1,
                    "file": "browsers.json",
                    "line_numbers": [line_num],
                    "original": f"Invalid JSON on line {line_num}",
                    "updated": "Valid JSON object",
                    "fix_explanation": f"Line {line_num} contains invalid JSON format.",
                    "severity": "high"
                })
        
        self.total_edge_entries = edge_count
        self.outdated_edge_entries = outdated_count
        
        # If no edge entries found, that's a problem
        if edge_count == 0:
            self.vulnerabilities.append({
                "id": len(self.vulnerabilities) + 1,
                "file": "browsers.json",
                "line_numbers": [1],
                "original": "No Edge browser entries found",
                "updated": "Should contain Edge browser data",
                "fix_explanation": "The browsers.json file should contain Edge browser user agent data with modern versions (114.0+).",
                "severity": "high"
            })
    
    def _extract_edge_version(self, user_agent: str) -> str:
        """Extract Edge version from user agent string"""
        # Pattern: Edge/18.19582 or Edg/114.0.1823.67
        patterns = [
            r'Edge/(\d+\.\d+)',
            r'Edg/(\d+\.\d+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, user_agent)
            if match:
                return match.group(1)
        return ""
    
    def _parse_version_number(self, version_str: str) -> float:
        """Parse version string to float for comparison"""
        try:
            # Extract major.minor (e.g., "18.19582" -> 18.19582)
            parts = version_str.split('.')
            if len(parts) >= 2:
                return float(f"{parts[0]}.{parts[1]}")
            return float(parts[0])
        except (ValueError, IndexError):
            return 0.0


def generate_report(is_valid: bool, vulnerabilities: List[Dict[str, Any]], output_path: str):
    """Generate report.json with vulnerability information"""
    
    # Count vulnerabilities by severity
    severity_counts = {
        "critical": 0,
        "high": 0,
        "medium": 0,
        "low": 0
    }
    
    for vuln in vulnerabilities:
        severity = vuln.get("severity", "medium")
        severity_counts[severity] = severity_counts.get(severity, 0) + 1
    
    report = {
        "summary": {
            "total_vulnerabilities": len(vulnerabilities),
            "critical": severity_counts["critical"],
            "high": severity_counts["high"],
            "medium": severity_counts["medium"],
            "low": severity_counts["low"]
        },
        "details": []
    }
    
    # Add vulnerability details (remove severity field for output)
    for vuln in vulnerabilities:
        detail = {
            "id": vuln["id"],
            "file": vuln["file"],
            "line_numbers": vuln["line_numbers"],
            "original": vuln["original"],
            "updated": vuln["updated"],
            "fix_explanation": vuln["fix_explanation"]
        }
        report["details"].append(detail)
    
    # Write report
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    return report


def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Usage: python auto_test.py <case_after|case_before>")
        print("Example:")
        print("  python auto_test.py case_after   # Should pass")
        print("  python auto_test.py case_before  # Should detect vulnerabilities")
        sys.exit(1)
    
    test_dir = sys.argv[1]
    
    if not os.path.exists(test_dir):
        print(f"Error: Directory '{test_dir}' does not exist")
        sys.exit(1)
    
    print(f"=" * 70)
    print(f"Running Edge Browser Version Validation Test")
    print(f"Test Directory: {test_dir}")
    print(f"=" * 70)
    print()
    
    # Run validation
    validator = EdgeVersionValidator(test_dir)
    is_valid, vulnerabilities = validator.run_validation()
    
    # Generate report
    report_path = "report.json"
    report = generate_report(is_valid, vulnerabilities, report_path)
    
    # Print results
    print(f"Validation Result: {'PASSED' if is_valid else 'FAILED'}")
    print(f"-" * 70)
    print(f"Total Vulnerabilities: {report['summary']['total_vulnerabilities']}")
    print(f"  Critical: {report['summary']['critical']}")
    print(f"  High:     {report['summary']['high']}")
    print(f"  Medium:   {report['summary']['medium']}")
    print(f"  Low:      {report['summary']['low']}")
    print()
    
    if vulnerabilities:
        print("Vulnerability Details:")
        print("-" * 70)
        for vuln in vulnerabilities:
            print(f"\n[ID {vuln['id']}] {vuln['file']} (lines: {vuln['line_numbers']})")
            print(f"  Original: {vuln['original']}")
            print(f"  Updated:  {vuln['updated']}")
            print(f"  Explanation: {vuln['fix_explanation']}")
    else:
        print("✓ No vulnerabilities detected. All Edge browser versions are up-to-date!")
    
    print()
    print(f"Report saved to: {report_path}")
    print("=" * 70)
    
    # Exit with appropriate code
    sys.exit(0 if is_valid else 1)


if __name__ == "__main__":
    main()
