"""
Automated test to verify all modifications made in case_after satisfy the issue requirements.

Requirements from issue:
1. Update Edge browser version to something more recent (114+ at least)
2. Restructure data to include metadata like:
   - usage percentages
   - OS info
   - actual version numbers
3. Enable filtering/sorting by these fields
"""

import sys
import json
import re
from pathlib import Path
from datetime import datetime


class AutoTestValidator:
    """Validates that case_after modifications satisfy all issue requirements."""
    
    def __init__(self):
        self.case_after_path = Path(__file__).parent / 'case_after'
        self.logs_dir = Path(__file__).parent / 'logs'
        self.log_file = self.logs_dir / 'test_run.log'
        self.test_results = []
        self.passed = 0
        self.failed = 0
        
    def log(self, message, level="INFO"):
        """Log a message to console and results list."""
        log_entry = f"[{level}] {message}"
        print(log_entry)
        self.test_results.append(log_entry)
        
    def test_edge_version_updated(self):
        """Verify Edge versions are 114+ (modern versions)."""
        self.log("\n" + "="*70)
        self.log("TEST 1: Edge Browser Version Update")
        self.log("="*70)
        
        try:
            browsers_file = self.case_after_path / 'src' / 'fake_useragent' / 'data' / 'browsers.json'
            with open(browsers_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            edge_data = data.get('edge', [])
            
            if not edge_data:
                self.log("FAIL: No Edge browser data found", "ERROR")
                self.failed += 1
                return False
            
            # Check if data is in new format (list of dicts)
            if not isinstance(edge_data[0], dict):
                self.log("FAIL: Data not in new format (expected dict with metadata)", "ERROR")
                self.failed += 1
                return False
            
            # Extract versions and validate
            min_required_version = 114
            all_versions = []
            
            for entry in edge_data:
                if 'version' not in entry:
                    self.log(f"FAIL: Entry missing 'version' field: {entry}", "ERROR")
                    self.failed += 1
                    return False
                
                version_str = entry['version']
                major_version = int(version_str.split('.')[0])
                all_versions.append(major_version)
                
                # Also verify version in user_agent string matches
                ua = entry.get('user_agent', '')
                ua_version_match = re.search(r'Edg[/\s](\d+)\.', ua)
                if ua_version_match:
                    ua_major = int(ua_version_match.group(1))
                    if ua_major != major_version:
                        self.log(f"FAIL: Version mismatch in UA string vs version field", "ERROR")
                        self.failed += 1
                        return False
            
            min_version = min(all_versions)
            max_version = max(all_versions)
            avg_version = sum(all_versions) / len(all_versions)
            
            self.log(f"Edge versions found: min={min_version}, max={max_version}, avg={avg_version:.1f}")
            self.log(f"Total Edge entries: {len(edge_data)}")
            
            if min_version >= min_required_version:
                self.log(f"PASS: All Edge versions >= {min_required_version} ✓", "SUCCESS")
                self.passed += 1
                return True
            else:
                self.log(f"FAIL: Some Edge versions < {min_required_version}", "ERROR")
                self.failed += 1
                return False
                
        except Exception as e:
            self.log(f"FAIL: Exception during test: {str(e)}", "ERROR")
            self.failed += 1
            return False
    
    def test_metadata_fields(self):
        """Verify data includes required metadata fields."""
        self.log("\n" + "="*70)
        self.log("TEST 2: Metadata Fields Present")
        self.log("="*70)
        
        try:
            browsers_file = self.case_after_path / 'src' / 'fake_useragent' / 'data' / 'browsers.json'
            with open(browsers_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            edge_data = data.get('edge', [])
            
            required_fields = ['user_agent', 'version', 'os', 'os_version', 'usage_percentage', 'release_year']
            
            all_fields_present = True
            for idx, entry in enumerate(edge_data):
                missing_fields = [field for field in required_fields if field not in entry]
                
                if missing_fields:
                    self.log(f"Entry {idx}: Missing fields {missing_fields}", "ERROR")
                    all_fields_present = False
            
            if all_fields_present:
                self.log(f"PASS: All entries have required metadata fields ✓", "SUCCESS")
                self.log(f"  Required fields: {', '.join(required_fields)}")
                self.passed += 1
                return True
            else:
                self.log("FAIL: Some entries missing required metadata fields", "ERROR")
                self.failed += 1
                return False
                
        except Exception as e:
            self.log(f"FAIL: Exception during test: {str(e)}", "ERROR")
            self.failed += 1
            return False
    
    def test_usage_percentages(self):
        """Verify usage percentages are present and valid."""
        self.log("\n" + "="*70)
        self.log("TEST 3: Usage Percentage Data")
        self.log("="*70)
        
        try:
            browsers_file = self.case_after_path / 'src' / 'fake_useragent' / 'data' / 'browsers.json'
            with open(browsers_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            edge_data = data.get('edge', [])
            
            valid_percentages = True
            total_percentage = 0
            
            for entry in edge_data:
                usage = entry.get('usage_percentage')
                if usage is None or not isinstance(usage, (int, float)) or usage < 0 or usage > 100:
                    self.log(f"FAIL: Invalid usage_percentage: {usage}", "ERROR")
                    valid_percentages = False
                else:
                    total_percentage += usage
            
            self.log(f"Total usage percentage across all entries: {total_percentage:.1f}%")
            
            if valid_percentages:
                self.log("PASS: All usage percentages are valid ✓", "SUCCESS")
                self.passed += 1
                return True
            else:
                self.log("FAIL: Invalid usage percentages found", "ERROR")
                self.failed += 1
                return False
                
        except Exception as e:
            self.log(f"FAIL: Exception during test: {str(e)}", "ERROR")
            self.failed += 1
            return False
    
    def test_os_info(self):
        """Verify OS info is present and varied."""
        self.log("\n" + "="*70)
        self.log("TEST 4: Operating System Information")
        self.log("="*70)
        
        try:
            browsers_file = self.case_after_path / 'src' / 'fake_useragent' / 'data' / 'browsers.json'
            with open(browsers_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            edge_data = data.get('edge', [])
            
            os_types = {}
            for entry in edge_data:
                os_name = entry.get('os')
                if not os_name:
                    self.log("FAIL: Entry missing OS information", "ERROR")
                    self.failed += 1
                    return False
                
                os_types[os_name] = os_types.get(os_name, 0) + 1
            
            self.log(f"OS types found: {list(os_types.keys())}")
            for os_name, count in os_types.items():
                self.log(f"  - {os_name}: {count} entries")
            
            # Should have at least Windows in the data
            if 'Windows 10' in os_types or 'Windows 11' in os_types or any('Windows' in os for os in os_types):
                self.log("PASS: OS information present with variety ✓", "SUCCESS")
                self.passed += 1
                return True
            else:
                self.log("FAIL: OS information incomplete", "ERROR")
                self.failed += 1
                return False
                
        except Exception as e:
            self.log(f"FAIL: Exception during test: {str(e)}", "ERROR")
            self.failed += 1
            return False
    
    def test_code_compatibility(self):
        """Verify fake.py code handles new data format."""
        self.log("\n" + "="*70)
        self.log("TEST 5: Code Compatibility with New Format")
        self.log("="*70)
        
        try:
            # Add case_after to path
            sys.path.insert(0, str(self.case_after_path / 'src'))
            
            from fake_useragent import FakeUserAgent
            
            ua = FakeUserAgent()
            
            # Test basic functionality
            edge_ua = ua.edge
            if not edge_ua or 'Edg/' not in edge_ua:
                self.log("FAIL: Cannot get Edge user agent", "ERROR")
                self.failed += 1
                return False
            
            self.log(f"Retrieved Edge UA: {edge_ua[:80]}...")
            
            # Test that it returns modern Edge
            version_match = re.search(r'Edg[/\s](\d+)\.', edge_ua)
            if version_match:
                version = int(version_match.group(1))
                if version >= 114:
                    self.log(f"PASS: Code returns modern Edge version ({version}) ✓", "SUCCESS")
                    self.passed += 1
                    return True
                else:
                    self.log(f"FAIL: Code returns outdated Edge version ({version})", "ERROR")
                    self.failed += 1
                    return False
            else:
                self.log("FAIL: Cannot extract Edge version from returned UA", "ERROR")
                self.failed += 1
                return False
                
        except Exception as e:
            self.log(f"FAIL: Exception during test: {str(e)}", "ERROR")
            self.failed += 1
            return False
    
    def test_new_methods_available(self):
        """Verify new filtering/querying methods are available."""
        self.log("\n" + "="*70)
        self.log("TEST 6: New Filtering Methods")
        self.log("="*70)
        
        try:
            sys.path.insert(0, str(self.case_after_path / 'src'))
            from fake_useragent import FakeUserAgent
            
            ua = FakeUserAgent()
            
            # Test version filtering
            if not hasattr(ua, 'get_by_version'):
                self.log("FAIL: Missing get_by_version method", "ERROR")
                self.failed += 1
                return False
            
            versioned_ua = ua.get_by_version('edge', min_version=118)
            if not versioned_ua:
                self.log("FAIL: get_by_version returned None", "ERROR")
                self.failed += 1
                return False
            
            self.log(f"Version-filtered UA: {versioned_ua[:80]}...")
            
            # Test OS filtering
            if not hasattr(ua, 'get_by_os'):
                self.log("FAIL: Missing get_by_os method", "ERROR")
                self.failed += 1
                return False
            
            os_ua = ua.get_by_os('edge', 'Windows 10')
            if os_ua:
                self.log(f"OS-filtered UA: {os_ua[:80]}...")
            
            # Test metadata retrieval
            if not hasattr(ua, 'get_metadata'):
                self.log("FAIL: Missing get_metadata method", "ERROR")
                self.failed += 1
                return False
            
            metadata = ua.get_metadata('edge')
            if not metadata or not isinstance(metadata[0], dict):
                self.log("FAIL: get_metadata doesn't return proper format", "ERROR")
                self.failed += 1
                return False
            
            self.log(f"Metadata entries: {len(metadata)}")
            self.log("PASS: All new filtering methods available and functional ✓", "SUCCESS")
            self.passed += 1
            return True
            
        except Exception as e:
            self.log(f"FAIL: Exception during test: {str(e)}", "ERROR")
            self.failed += 1
            return False
    
    def test_old_version_removed(self):
        """Verify old Edge 18.x versions are no longer present."""
        self.log("\n" + "="*70)
        self.log("TEST 7: Old Versions Removed")
        self.log("="*70)
        
        try:
            browsers_file = self.case_after_path / 'src' / 'fake_useragent' / 'data' / 'browsers.json'
            with open(browsers_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Check for old Edge version patterns
            old_patterns = ['Edge/18.', '18.19582', '18.19577', '18.17720', '18.14383']
            
            found_old = []
            for pattern in old_patterns:
                if pattern in content:
                    found_old.append(pattern)
            
            if found_old:
                self.log(f"FAIL: Old Edge versions still present: {found_old}", "ERROR")
                self.failed += 1
                return False
            else:
                self.log("PASS: All old Edge 18.x versions removed ✓", "SUCCESS")
                self.passed += 1
                return True
                
        except Exception as e:
            self.log(f"FAIL: Exception during test: {str(e)}", "ERROR")
            self.failed += 1
            return False
    
    def write_log_file(self):
        """Write test results to log file."""
        self.logs_dir.mkdir(exist_ok=True)
        
        with open(self.log_file, 'w', encoding='utf-8') as f:
            f.write("="*70 + "\n")
            f.write("AUTOMATED TEST RUN RESULTS\n")
            f.write(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("="*70 + "\n\n")
            
            for result in self.test_results:
                f.write(result + "\n")
            
            f.write("\n" + "="*70 + "\n")
            f.write("FINAL SUMMARY\n")
            f.write("="*70 + "\n")
            f.write(f"Total Tests: {self.passed + self.failed}\n")
            f.write(f"Passed: {self.passed}\n")
            f.write(f"Failed: {self.failed}\n")
            
            if self.failed == 0:
                f.write("\n✓ OVERALL RESULT: PASS\n")
                f.write("All modifications successfully satisfy the issue requirements.\n")
            else:
                f.write("\n✗ OVERALL RESULT: FAIL\n")
                f.write(f"{self.failed} test(s) failed. Please review the modifications.\n")
            
            f.write("="*70 + "\n")
        
        self.log(f"\nLog file written to: {self.log_file}")
    
    def run_all_tests(self):
        """Run all validation tests."""
        self.log("="*70)
        self.log("STARTING AUTOMATED VALIDATION")
        self.log("="*70)
        self.log(f"Testing case_after at: {self.case_after_path}")
        
        # Run all tests
        self.test_edge_version_updated()
        self.test_metadata_fields()
        self.test_usage_percentages()
        self.test_os_info()
        self.test_code_compatibility()
        self.test_new_methods_available()
        self.test_old_version_removed()
        
        # Summary
        self.log("\n" + "="*70)
        self.log("FINAL SUMMARY")
        self.log("="*70)
        self.log(f"Total Tests: {self.passed + self.failed}")
        self.log(f"Passed: {self.passed}")
        self.log(f"Failed: {self.failed}")
        
        if self.failed == 0:
            self.log("\n✓ OVERALL RESULT: PASS", "SUCCESS")
            self.log("All modifications successfully satisfy the issue requirements.")
        else:
            self.log("\n✗ OVERALL RESULT: FAIL", "ERROR")
            self.log(f"{self.failed} test(s) failed. Please review the modifications.")
        
        # Write log file
        self.write_log_file()
        
        return self.failed == 0


if __name__ == "__main__":
    validator = AutoTestValidator()
    success = validator.run_all_tests()
    sys.exit(0 if success else 1)
