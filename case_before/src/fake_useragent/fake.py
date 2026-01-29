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
        """Get list of user agents for a specific browser."""
        return self.browsers_data.get(browser, [])
    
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
