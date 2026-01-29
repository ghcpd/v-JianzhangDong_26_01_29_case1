"""Core FakeUserAgent class implementation."""

import json
import random
from pathlib import Path


class FakeUserAgent:
    """Generate random user agent strings."""
    
    def __init__(self):
        """Initialize with browser data from local JSON file."""
        self.data_file = Path(__file__).parent / 'data' / 'browsers.json'
        self.browsers_data = self._load_data()
    
    def _load_data(self):
        """Load browser data from JSON file."""
        with open(self.data_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _get_browser_list(self, browser):
        """Get list of user agents for a specific browser.
        
        Returns list of user agent strings for backward compatibility.
        """
        browser_entries = self.browsers_data.get(browser, [])
        
        # Handle both old format (list of strings) and new format (list of dicts)
        if browser_entries and isinstance(browser_entries[0], dict):
            return [entry['user_agent'] for entry in browser_entries]
        return browser_entries
    
    def _get_browser_entries(self, browser):
        """Get full entries with metadata for a specific browser.
        
        Returns list of dict entries with metadata.
        """
        return self.browsers_data.get(browser, [])
    
    def get_by_version(self, browser, min_version=None, max_version=None):
        """Get user agents filtered by version range.
        
        Args:
            browser: Browser name (e.g., 'edge')
            min_version: Minimum version (e.g., 114)
            max_version: Maximum version (e.g., 120)
        
        Returns:
            Random user agent string matching version criteria, or None
        """
        entries = self._get_browser_entries(browser)
        filtered = []
        
        for entry in entries:
            if isinstance(entry, dict) and 'version' in entry:
                # Extract major version number
                version_str = entry['version'].split('.')[0]
                try:
                    version = int(version_str)
                    if (min_version is None or version >= min_version) and \
                       (max_version is None or version <= max_version):
                        filtered.append(entry['user_agent'])
                except ValueError:
                    continue
        
        return random.choice(filtered) if filtered else None
    
    def get_by_os(self, browser, os_name):
        """Get user agents filtered by operating system.
        
        Args:
            browser: Browser name (e.g., 'edge')
            os_name: OS name (e.g., 'Windows 10', 'macOS', 'Linux')
        
        Returns:
            Random user agent string for the specified OS, or None
        """
        entries = self._get_browser_entries(browser)
        filtered = []
        
        for entry in entries:
            if isinstance(entry, dict) and entry.get('os', '').lower() == os_name.lower():
                filtered.append(entry['user_agent'])
        
        return random.choice(filtered) if filtered else None
    
    def get_metadata(self, browser):
        """Get all metadata entries for a browser.
        
        Args:
            browser: Browser name (e.g., 'edge')
        
        Returns:
            List of dict entries with full metadata
        """
        return self._get_browser_entries(browser)
    
    @property
    def edge(self):
        """Get a random Edge user agent."""
        agents = self._get_browser_list('edge')
        return random.choice(agents) if agents else None
    
    def __getattr__(self, name):
        """Get random user agent for any browser."""
        agents = self._get_browser_list(name)
        if agents:
            return random.choice(agents)
        raise AttributeError(f"Browser '{name}' not found in data")
