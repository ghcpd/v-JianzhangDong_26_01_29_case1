"""Core FakeUserAgent class implementation."""

import json
import random
import re
from pathlib import Path


class FakeUserAgent:
    """Generate random user agent strings with metadata-aware filtering.

    Supports both legacy (list of strings) and structured (list of dicts) data.
    """

    def __init__(self):
        """Initialize with browser data from local JSON file."""
        self.data_file = Path(__file__).parent / 'data' / 'browsers.json'
        self.raw_data = self._load_data()
        self.browsers_data = self._normalize_browsers_data(self.raw_data)

    def _load_data(self):
        """Load browser data from JSON file."""
        with open(self.data_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    @staticmethod
    def _parse_version_from_ua(ua: str):
        """Extract version (string, major) from a UA string for Edge formats.

        Supports Edge/xx, Edg/xx, EdgA/xx, EdgiOS/xx, etc. (any Edg* token).
        """
        patterns = [r"Edg[a-zA-Z]*[/\s]([0-9]+(?:\.[0-9]+){0,3})", r"Edge[/\s]([0-9]+(?:\.[0-9]+){0,3})"]
        for pat in patterns:
            m = re.search(pat, ua)
            if m:
                version_str = m.group(1)
                major = int(version_str.split('.')[0]) if version_str else None
                return version_str, major
        return None, None

    def _normalize_entry(self, browser: str, entry):
        """Normalize an entry to a dict with at least `ua`, `version`, `major_version` keys."""
        if isinstance(entry, str):
            version_str, major = self._parse_version_from_ua(entry)
            return {
                "ua": entry,
                "version": version_str,
                "major_version": major,
                "os": None,
                "os_family": None,
                "device_type": None,
                "engine": None,
                "engine_version": None,
                "arch": None,
                "channel": None,
                "usage_percent": None,
                "last_seen": None,
                "source": None,
            }
        elif isinstance(entry, dict):
            # Ensure required keys exist
            ua = entry.get("ua") or entry.get("user_agent") or entry.get("ua_string")
            if not ua:
                raise ValueError(f"Entry for browser '{browser}' is missing 'ua' field: {entry}")
            version = entry.get("version")
            major = entry.get("major_version")
            if not version or major is None:
                parsed_version, parsed_major = self._parse_version_from_ua(ua)
                version = version or parsed_version
                major = major if major is not None else parsed_major
            normalized = {
                "ua": ua,
                "version": version,
                "major_version": major,
                "os": entry.get("os"),
                "os_family": entry.get("os_family"),
                "device_type": entry.get("device_type"),
                "engine": entry.get("engine"),
                "engine_version": entry.get("engine_version"),
                "arch": entry.get("arch"),
                "channel": entry.get("channel"),
                "usage_percent": entry.get("usage_percent"),
                "last_seen": entry.get("last_seen"),
                "source": entry.get("source"),
            }
            return normalized
        else:
            raise TypeError(f"Unsupported entry type for browser '{browser}': {type(entry)}")

    def _normalize_browsers_data(self, raw):
        """Normalize raw data to {browser: [normalized entries...]} dict."""
        # Some datasets may nest under "browsers" key
        browser_map = raw.get("browsers") if isinstance(raw, dict) and "browsers" in raw else raw
        normalized = {}
        for browser, entries in browser_map.items():
            if browser.startswith('_'):
                continue
            normalized_entries = [self._normalize_entry(browser, e) for e in entries]
            normalized[browser] = normalized_entries
        return normalized

    def _get_browser_list(self, browser):
        """Get list of normalized entries for a specific browser."""
        return self.browsers_data.get(browser, [])

    def _filter_entries(self, entries, *, min_version=None, max_version=None, os=None, os_family=None,
                        device_type=None, channel=None, predicate=None):
        """Filter entries by metadata and optional custom predicate.

        min_version/max_version accept either int (major) or version string.
        """
        def version_to_major(v):
            if v is None:
                return None
            if isinstance(v, int):
                return v
            try:
                return int(str(v).split('.')[0])
            except Exception:
                return None

        min_major = version_to_major(min_version)
        max_major = version_to_major(max_version)

        def match(entry):
            if min_major is not None and (entry.get("major_version") is None or entry["major_version"] < min_major):
                return False
            if max_major is not None and (entry.get("major_version") is None or entry["major_version"] > max_major):
                return False
            if os is not None and entry.get("os") != os:
                return False
            if os_family is not None and entry.get("os_family") != os_family:
                return False
            if device_type is not None and entry.get("device_type") != device_type:
                return False
            if channel is not None and entry.get("channel") != channel:
                return False
            if predicate is not None and not predicate(entry):
                return False
            return True

        return [e for e in entries if match(e)]

    def get_random(self, browser='edge', **filters):
        """Get a random user agent string for the given browser with optional filters.

        Example filters: min_version=114, os_family='Windows', device_type='mobile', channel='stable'
        """
        entries = self._get_browser_list(browser)
        filtered = self._filter_entries(entries, **filters) if filters else entries
        if not filtered:
            raise LookupError(f"No user agents found for browser '{browser}' with filters {filters}")
        return random.choice(filtered)["ua"]

    def list_user_agents(self, browser='edge', **filters):
        """Return list of user agent strings for a browser, optionally filtered."""
        entries = self._get_browser_list(browser)
        filtered = self._filter_entries(entries, **filters) if filters else entries
        return [e["ua"] for e in filtered]

    def list_entries(self, browser='edge', **filters):
        """Return list of full entry dicts for a browser, optionally filtered."""
        entries = self._get_browser_list(browser)
        return self._filter_entries(entries, **filters) if filters else entries

    @property
    def edge(self):
        """Get a random Edge user agent."""
        return self.get_random('edge')

    def __getattr__(self, name):
        """Get random user agent for any browser (fallback property access)."""
        entries = self._get_browser_list(name)
        if entries:
            return random.choice(entries)["ua"]
        raise AttributeError(f"Browser '{name}' not found in data")
