# Case After - Updated Edge Browser Data with Metadata

## ✅ What Changed
- **Modern Edge versions**: All Edge user agents are **>= 114** (including 120/128/130/131 builds across Windows, macOS, Android, iOS).
- **Richer data schema**: `browsers.json` now includes metadata fields such as `version`, `major`, `os`, `device_type`, `channel`, `usage_pct`, `last_seen`, etc.
- **Backward compatibility**: `FakeUserAgent` still accepts the legacy list-of-strings format but normalizes entries into a consistent metadata-rich structure.
- **Filtering support**: Use `_get_browser_list(..., min_version=..., channel=..., device_type=...)` or `get_random(...)` to filter user agents.

## 📁 Project Structure (case_after)
```
case_after/
├── src/
│   └── fake_useragent/
│       ├── __init__.py              # Package initialization
│       ├── fake.py                  # Updated FakeUserAgent with filtering & schema normalization
│       └── data/
│           ├── __init__.py
│           └── browsers.json        # Updated Edge data with metadata
├── test_edge_version.py             # Validation script for updated schema
├── auto_test_generated.py           # Automated verification & logging to logs/test_run.log
├── run_test.bat                     # Windows batch file to run test_edge_version.py
└── README.md
```

## 🗂️ New `browsers.json` Schema (excerpt)
```json
{
  "schema_version": "1.0.0",
  "generated_at": "2026-01-29T00:00:00Z",
  "browsers": {
    "edge": [
      {
        "ua": "Mozilla/5.0 ... Edg/130.0.2849.80",
        "version": "130.0.2849.80",
        "major": 130,
        "channel": "stable",
        "os": "Windows",
        "device_type": "desktop",
        "usage_pct": 28.4,
        "last_seen": "2025-12-15"
      },
      { "ua": "... Edg/114.0.1823.51", "version": "114.0.1823.51", ... }
    ],
    "edge_android": [ { "ua": "... EdgA/130.0.2849.70", ... } ],
    "edge_ios": [ { "ua": "... EdgiOS/130.2849.52", ... } ],
    "edge_mac": [ { "ua": "... Edg/120.0.2210.61", ... } ]
  }
}
```

## 🧠 FakeUserAgent Highlights
- Automatically normalizes legacy data (list of strings) into metadata-rich entries.
- Filtering options via `_get_browser_list`:
  - `min_version`, `max_version`, `major`
  - `os`, `os_contains`, `device_type`, `channel`, `min_usage_pct`
- `get_random(browser, **filters)` helper returns a filtered random UA string.
- Attribute access (`ua.edge`, `ua.edge_ios`, etc.) returns a random UA string for that key.

## ▶️ How to Run Tests

### Quick validation (Windows)
```cmd
cd case_after
run_test.bat
```

### Cross-platform
```bash
cd case_after
python test_edge_version.py
```

### Automated verification & logging
```bash
cd case_after
python auto_test_generated.py
```
This writes results to `logs/test_run.log` (creating `logs/` if missing) with a clear **PASS/FAIL** summary.

## 🔍 Expectations
- All Edge versions in data should be **>= 114**.
- Each entry has meaningful metadata fields (`ua`, `version`, `os`, `device_type`, `usage_pct`, `last_seen`, etc.).
- Filtering should work as demonstrated in `test_edge_version.py` and validated by `auto_test_generated.py`.

## 🧩 Compatibility Notes
- Legacy consumers can still call `_get_browser_list("edge", as_strings=True)` to get UA strings.
- `__getattr__` continues to serve random UA strings for any browser key present.
