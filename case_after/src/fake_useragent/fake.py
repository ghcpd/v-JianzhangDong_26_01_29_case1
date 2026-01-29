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
        """Load browser data from JSONL file (one JSON object per line)."""
        data = {}
        with open(self.data_file, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    entry = json.loads(line)
                    browser = entry.get('browser')
                    if browser:
                        if browser not in data:
                            data[browser] = []
                        data[browser].append(entry)
        return data
    
    def _get_browser_list(self, browser):
        """Get list of user agents for a specific browser."""
        return self.browsers_data.get(browser, [])
    
    @property
    def edge(self):
        """Get a random Edge user agent."""
        agents = self._get_browser_list('edge')
        if agents:
            entry = random.choice(agents)
            return entry.get('useragent', entry)
        return None
    
    def __getattr__(self, name):
        """Get random user agent for any browser."""
        agents = self._get_browser_list(name)
        if agents:
            entry = random.choice(agents)
            # Return useragent string if it's a dict, otherwise the entry itself
            return entry.get('useragent', entry) if isinstance(entry, dict) else entry
        raise AttributeError(f"Browser '{name}' not found in data")
