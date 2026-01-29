"""Core FakeUserAgent class implementation with richer metadata support.

This module now supports a structured `browsers.json` schema with metadata such as
`version`, `os`, `device_type`, `channel`, and `usage_pct`, while remaining
backward compatible with the legacy list-of-strings format.
"""

from __future__ import annotations

import json
import random
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional


class FakeUserAgent:
    """Generate random user agent strings with optional filtering.

    Data sources:
    - New schema: `{ "browsers": { "edge": [ {"ua": "...", "version": "130.0...", ...} ] } }`
    - Legacy schema: `{ "edge": ["ua1", "ua2", ...] }`
    """

    def __init__(self, data_file: Optional[str | Path] = None):
        """Initialize with browser data from local JSON file.

        Parameters
        ----------
        data_file : Optional[str | Path]
            Custom path to `browsers.json` (defaults to packaged data).
        """

        self.data_file = Path(data_file) if data_file else Path(__file__).parent / "data" / "browsers.json"
        self.browsers_data: Dict[str, Any] = self._load_data()
        # Normalized structure: Dict[str, List[Dict[str, Any]]]
        self.browsers: Dict[str, List[Dict[str, Any]]] = self._normalize_data(self.browsers_data)

    # ------------------------------------------------------------------
    # Data loading and normalization
    # ------------------------------------------------------------------
    def _load_data(self) -> Dict[str, Any]:
        """Load browser data from JSON file."""
        with open(self.data_file, "r", encoding="utf-8") as f:
            return json.load(f)

    def _normalize_data(self, raw: Any) -> Dict[str, List[Dict[str, Any]]]:
        """Normalize raw schema into a consistent dict-of-lists-of-dicts.

        Supports both the legacy format and the new `browsers` container.
        """

        if isinstance(raw, dict) and "browsers" in raw:
            source_browsers = raw.get("browsers", {}) or {}
        elif isinstance(raw, dict):
            # Legacy format: dict of browser -> list of strings
            source_browsers = raw
        else:
            source_browsers = {}

        normalized: Dict[str, List[Dict[str, Any]]] = {}

        for browser, entries in source_browsers.items():
            if not isinstance(entries, list):
                continue
            bucket: List[Dict[str, Any]] = []
            for entry in entries:
                if isinstance(entry, str):
                    bucket.append(self._wrap_string(browser, entry))
                elif isinstance(entry, dict):
                    bucket.append(self._normalize_entry(browser, entry))
            if bucket:
                normalized[browser.lower()] = bucket
        return normalized

    def _wrap_string(self, browser: str, ua_str: str) -> Dict[str, Any]:
        """Wrap a bare UA string into a normalized entry with inferred metadata."""
        version = self._extract_version(ua_str) or ""
        return {
            "browser": browser.lower(),
            "ua": ua_str,
            "version": version,
            "major": self._major_from_version(version),
            "channel": "",
            "os": "",
            "os_version": "",
            "platform": "",
            "device_type": "",
            "arch": "",
            "engine": "",
            "engine_version": "",
            "usage_pct": None,
            "last_seen": None,
            "source": "legacy_import",
        }

    def _normalize_entry(self, browser: str, entry: Dict[str, Any]) -> Dict[str, Any]:
        """Ensure required keys exist and infer version/major if missing."""
        ua_str = entry.get("ua") or entry.get("user_agent") or entry.get("userAgent")
        if not ua_str:
            # If entry is malformed, drop it silently to avoid breaking consumers
            return self._wrap_string(browser, "")

        version = entry.get("version") or self._extract_version(ua_str) or ""
        normalized_entry = {
            "browser": (entry.get("browser") or browser or "").lower(),
            "ua": ua_str,
            "version": version,
            "major": self._major_from_version(version),
            "channel": entry.get("channel", ""),
            "os": entry.get("os", ""),
            "os_version": entry.get("os_version", entry.get("osVersion", "")),
            "platform": entry.get("platform", ""),
            "device_type": entry.get("device_type", entry.get("deviceType", "")),
            "arch": entry.get("arch", ""),
            "engine": entry.get("engine", ""),
            "engine_version": entry.get("engine_version", entry.get("engineVersion", "")),
            "usage_pct": entry.get("usage_pct", entry.get("usagePct", entry.get("usage", None))),
            "last_seen": entry.get("last_seen", entry.get("lastSeen", None)),
            "source": entry.get("source", ""),
        }
        return normalized_entry

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    _VERSION_PATTERN = re.compile(r"(?:EdgA|EdgiOS|Edg|Edge)[/ ](\d+(?:\.\d+)+)")

    @classmethod
    def _extract_version(cls, ua: str) -> Optional[str]:
        if not ua:
            return None
        match = cls._VERSION_PATTERN.search(ua)
        return match.group(1) if match else None

    @staticmethod
    def _version_tuple(version: str | float | int | None) -> Optional[tuple]:
        if version is None:
            return None
        if isinstance(version, (int, float)):
            # Convert numerics like 130.0 to tuple
            parts = str(version).split(".")
        else:
            parts = re.findall(r"\d+", str(version))
        try:
            return tuple(int(p) for p in parts)
        except ValueError:
            return None

    @classmethod
    def _major_from_version(cls, version: str | float | int | None) -> Optional[int]:
        vt = cls._version_tuple(version)
        return vt[0] if vt else None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def _get_browser_list(
        self,
        browser: str,
        *,
        as_strings: bool = False,
        os: Optional[str] = None,
        os_contains: Optional[str] = None,
        device_type: Optional[str] = None,
        channel: Optional[str] = None,
        min_version: Optional[str | float | int] = None,
        max_version: Optional[str | float | int] = None,
        major: Optional[int] = None,
        min_usage_pct: Optional[float] = None,
    ) -> List[Any]:
        """Get list of UA entries for a specific browser with optional filters.

        Parameters
        ----------
        browser : str
            Browser key (e.g., "edge", "edge_android", "edge_ios").
        as_strings : bool
            Return only the `ua` strings if True; otherwise return entry dicts.
        os, os_contains, device_type, channel : Optional[str]
            Filter entries by metadata fields (case-insensitive substring match for *_contains).
        min_version, max_version, major : Optional[str | float | int]
            Version filtering (inclusive). Versions parsed into tuples for comparison.
        min_usage_pct : Optional[float]
            Filter by minimum usage percentage if provided.
        """

        browser_key = browser.lower()
        entries = list(self.browsers.get(browser_key, []))

        def matches(entry: Dict[str, Any]) -> bool:
            if os and entry.get("os", "").lower() != os.lower():
                return False
            if os_contains and os_contains.lower() not in entry.get("os", "").lower():
                return False
            if device_type and entry.get("device_type", "").lower() != device_type.lower():
                return False
            if channel and entry.get("channel", "").lower() != channel.lower():
                return False
            if min_usage_pct is not None:
                usage = entry.get("usage_pct")
                if usage is None or float(usage) < float(min_usage_pct):
                    return False
            if major is not None:
                if entry.get("major") is None or int(entry.get("major")) != int(major):
                    return False
            # Version range filtering
            min_vt = self._version_tuple(min_version)
            max_vt = self._version_tuple(max_version)
            cur_vt = self._version_tuple(entry.get("version"))
            if min_vt and (cur_vt is None or cur_vt < min_vt):
                return False
            if max_vt and (cur_vt is None or cur_vt > max_vt):
                return False
            return True

        filtered = [e for e in entries if matches(e)]
        if as_strings:
            return [e.get("ua", "") for e in filtered if e.get("ua")]
        return filtered

    def get_random(self, browser: str, **filters: Any) -> Optional[str]:
        """Return a random user agent string for a browser with optional filters."""
        agents = self._get_browser_list(browser, as_strings=True, **filters)
        return random.choice(agents) if agents else None

    @property
    def edge(self) -> Optional[str]:
        """Get a random Edge (desktop) user agent string."""
        return self.get_random("edge")

    def __getattr__(self, name: str) -> Any:
        """Get random user agent for any browser key (e.g., `edge_ios`)."""
        agents = self._get_browser_list(name, as_strings=True)
        if agents:
            return random.choice(agents)
        raise AttributeError(f"Browser '{name}' not found in data")

