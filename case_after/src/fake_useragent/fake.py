"""Core FakeUserAgent class implementation."""

import json
import random
import re
from pathlib import Path
from typing import Optional


class FakeUserAgent:
    """Generate random user agent strings."""
    
    def __init__(self):
        """Initialize with browser data from local JSON file."""
        self.data_file = Path(__file__).parent / 'data' / 'browsers.json'
        self.browsers_data = self._load_data()
    
    def _load_data(self):
        """Load browser data from JSON file."""
        with open(self.data_file, 'r', encoding='utf-8') as f:
            raw = json.load(f)
        return self._normalize_data(raw)

    @staticmethod
    def _extract_browser_version(user_agent: str) -> Optional[str]:
        match = re.search(r'(?:Edg|Edge)/(\d+(?:\.\d+)*)', user_agent)
        return match.group(1) if match else None

    def _normalize_entry(self, entry):
        if isinstance(entry, str):
            return {
                'user_agent': entry,
                'version': self._extract_browser_version(entry),
                'os': None,
                'usage_pct': None,
            }

        if isinstance(entry, dict):
            if 'user_agent' not in entry and 'ua' in entry:
                entry = {**entry, 'user_agent': entry['ua']}
            if 'user_agent' in entry and 'version' not in entry:
                entry = {**entry, 'version': self._extract_browser_version(entry['user_agent'])}
            return entry

        return None

    def _normalize_data(self, raw):
        """Normalize supported JSON schemas into browser -> list[dict] entries."""
        normalized = {}

        if isinstance(raw, dict) and 'browsers' in raw and isinstance(raw['browsers'], dict):
            browsers = raw['browsers']
            for browser_name, payload in browsers.items():
                entries = None
                if isinstance(payload, dict) and isinstance(payload.get('entries'), list):
                    entries = payload['entries']
                elif isinstance(payload, list):
                    entries = payload

                if isinstance(entries, list):
                    cleaned = []
                    for entry in entries:
                        normalized_entry = self._normalize_entry(entry)
                        if normalized_entry and normalized_entry.get('user_agent'):
                            cleaned.append(normalized_entry)
                    normalized[browser_name] = cleaned
            return normalized

        if isinstance(raw, dict):
            for browser_name, entries in raw.items():
                if not isinstance(entries, list):
                    continue
                cleaned = []
                for entry in entries:
                    normalized_entry = self._normalize_entry(entry)
                    if normalized_entry and normalized_entry.get('user_agent'):
                        cleaned.append(normalized_entry)
                normalized[browser_name] = cleaned

        return normalized

    def get_browser_entries(self, browser):
        """Return structured browser entries (with metadata)."""
        return list(self.browsers_data.get(browser, []))
    
    def _get_browser_list(self, browser):
        """Get list of user agents for a specific browser."""
        entries = self.browsers_data.get(browser, [])
        return [entry['user_agent'] for entry in entries if isinstance(entry, dict) and entry.get('user_agent')]
    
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
