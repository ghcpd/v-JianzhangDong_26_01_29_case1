"""Core FakeUserAgent class implementation with metadata support."""

import json
import random
import re
from pathlib import Path
from typing import Any, Dict, List, Optional


class FakeUserAgent:
    """Generate random user agent strings with metadata and filtering."""

    def __init__(self, data_file: Optional[Path] = None):
        """Initialize with browser data from local JSON file."""
        self.data_file = Path(data_file) if data_file else Path(__file__).parent / 'data' / 'browsers.json'
        self.browsers_data: Dict[str, List[Dict[str, Any]]] = self._load_data()

    # ---------------------- Data loading & normalization ---------------------
    def _load_data(self) -> Dict[str, List[Dict[str, Any]]]:
        with open(self.data_file, 'r', encoding='utf-8') as f:
            raw = json.load(f)
        normalized: Dict[str, List[Dict[str, Any]]] = {}
        for browser, entries in raw.items():
            normalized[browser] = [self._normalize_entry(browser, entry) for entry in entries]
        return normalized

    def _normalize_entry(self, browser: str, entry: Any) -> Dict[str, Any]:
        if isinstance(entry, dict):
            e = dict(entry)
            e.setdefault('browser', browser)
            e.setdefault('user_agent', e.get('ua') or e.get('userAgent') or e.get('ua_string'))
            if not e.get('version'):
                e['version'] = self._extract_version(e.get('user_agent', ''), browser)
            if not e.get('os'):
                e['os'] = self._extract_os(e.get('user_agent', ''))
            e['usage_percent'] = self._normalize_usage(e.get('usage_percent', 1.0))
            return e
        elif isinstance(entry, str):
            return {
                'browser': browser,
                'user_agent': entry,
                'version': self._extract_version(entry, browser),
                'os': self._extract_os(entry),
                'usage_percent': 1.0,
            }
        else:
            raise ValueError(f"Unsupported entry type for browser '{browser}': {type(entry)}")

    def _normalize_usage(self, value: Any) -> float:
        try:
            return float(value)
        except Exception:
            return 1.0

    # ---------------------------- Parsing helpers ---------------------------
    def _extract_version(self, ua: str, browser: str) -> Optional[str]:
        patterns = {
            'edge': r'(?:Edge|Edg)/(\d+(?:\.\d+)*)',
            'chrome': r'Chrome/(\d+(?:\.\d+)*)',
            'firefox': r'Firefox/(\d+(?:\.\d+)*)',
            'safari': r'Version/(\d+(?:\.\d+)*)',
            'opera': r'OPR/(\d+(?:\.\d+)*)',
        }
        pat = patterns.get(browser, r'/(\d+(?:\.\d+)*)')
        m = re.search(pat, ua)
        return m.group(1) if m else None

    def _extract_os(self, ua: str) -> Optional[str]:
        if 'Windows NT 10.0' in ua:
            return 'Windows 10/11'
        if 'Windows NT 6.1' in ua:
            return 'Windows 7'
        if 'Intel Mac OS X' in ua:
            return 'macOS'
        if 'Android' in ua:
            return 'Android'
        if 'iPhone' in ua or 'iPad' in ua:
            return 'iOS'
        return None

    def _version_tuple(self, v: Optional[str]) -> tuple:
        if v is None:
            return ()
        parts = re.findall(r'\d+', str(v))
        return tuple(int(p) for p in parts)

    def _version_ge(self, v: Optional[str], minimum: Optional[str]) -> bool:
        if minimum is None:
            return True
        return self._version_tuple(v) >= self._version_tuple(minimum)

    def _version_le(self, v: Optional[str], maximum: Optional[str]) -> bool:
        if maximum is None:
            return True
        return self._version_tuple(v) <= self._version_tuple(maximum)

    # ------------------------------- Public API ------------------------------
    @property
    def browsers(self) -> List[str]:
        return list(self.browsers_data.keys())

    def _get_browser_list(self, browser: str) -> List[Dict[str, Any]]:
        return self.browsers_data.get(browser, [])

    def filter(
        self,
        browser: str,
        os: Optional[str] = None,
        min_version: Optional[str] = None,
        max_version: Optional[str] = None,
        version_regex: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        entries = self._get_browser_list(browser)

        def matches(e: Dict[str, Any]) -> bool:
            if os and e.get('os') and os.lower() not in str(e.get('os')).lower():
                return False
            v = e.get('version')
            if min_version and not self._version_ge(v, min_version):
                return False
            if max_version and not self._version_le(v, max_version):
                return False
            if version_regex and not re.search(version_regex, e.get('user_agent', '')):
                return False
            return True

        return [e for e in entries if matches(e)]

    def random(self, browser: str, include_metadata: bool = False, **filters) -> Optional[Any]:
        matches = self.filter(browser, **filters)
        if not matches:
            return None
        weights = [e.get('usage_percent', 1.0) or 1.0 for e in matches]
        choice = random.choices(matches, weights=weights, k=1)[0]
        return choice if include_metadata else choice.get('user_agent', choice)

    # Aliases
    def get(self, browser: str, **filters) -> Optional[Any]:
        return self.random(browser, **filters)

    def list(self, browser: str, include_metadata: bool = False) -> List[Any]:
        entries = self._get_browser_list(browser)
        return entries if include_metadata else [e.get('user_agent', e) for e in entries]

    @property
    def edge(self) -> Optional[str]:
        return self.random('edge')

    def __getattr__(self, name: str) -> Any:
        if name in self.browsers_data:
            result = self.random(name)
            if result is None:
                raise AttributeError(f"Browser '{name}' not found in data")
            return result
        raise AttributeError(f"Browser '{name}' not found in data")

    def __dir__(self):
        return sorted(set(super().__dir__()) | set(self.browsers_data.keys()))
