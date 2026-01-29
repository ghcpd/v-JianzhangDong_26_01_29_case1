# Case After - Updated Edge Browser Data with Metadata

## ✅ What Changed
- 🚀 **Edge versions updated** to modern Chromium-based builds (≥129, including 130/131/132 channels).
- 🧱 **Data schema upgraded** to **structured entries** with rich metadata (`ua`, `version`, `major_version`, `os`, `os_family`, `device_type`, `channel`, `usage_percent`, etc.).
- 🔍 **Filtering/sorting supported** via `FakeUserAgent.get_random`, `list_user_agents`, and `list_entries` with filters like `min_version`, `os_family`, `device_type`, `channel`.
- 🔄 **Backward compatibility**: legacy string entries still normalize correctly if present.
- 🧪 **Auto verification**: `auto_test_generated.py` validates data freshness, schema, and filtering, writing results to `logs/test_run.log`.

## 📁 Project Structure
```
case_after/
├── src/
│   └── fake_useragent/
│       ├── __init__.py              # Package initialization (__version__=1.2.0)
│       ├── fake.py                  # FakeUserAgent with metadata-aware filtering
│       └── data/
│           ├── __init__.py
│           └── browsers.json        # UPDATED Edge data (schema v2.0)
├── test_edge_version.py             # Demo/validation script (post-fix)
├── auto_test_generated.py           # ✅ Automated verification & logging
├── run_test.bat                     # Windows batch to run auto tests
└── README.md                        # This file
```

## 🧾 Data Schema (excerpt)
`src/fake_useragent/data/browsers.json`
```jsonc
{
  "_meta": { "schema_version": "2.0", "generated_at": "2026-01-29" },
  "edge": [
    {
      "ua": "Mozilla/5.0 ... Edg/130.0.2849.80",
      "version": "130.0.2849.80",
      "major_version": 130,
      "os": "Windows 10 64-bit",
      "os_family": "Windows",
      "device_type": "desktop",
      "channel": "stable",
      "usage_percent": 24.7,
      "last_seen": "2026-01",
      "source": "StatCounter GlobalStats 2026-01"
    },
    { "ua": "...EdgA/130.0.0.0", "os_family": "Android", "device_type": "mobile", ... },
    { "ua": "...EdgiOS/130.0.0.0", "os_family": "iOS", "engine": "WebKit", ... },
    { "ua": "...Edg/131.0.2903.11", "channel": "beta", ... },
    { "ua": "...Edg/132.0.2920.3", "channel": "dev", ... }
  ]
}
```

## 🛠 API Usage
```python
from fake_useragent import FakeUserAgent
ua = FakeUserAgent()
ua.edge  # random Edge UA string (modern)
ua.get_random('edge', min_version=125, os_family='Windows')
ua.get_random('edge', device_type='mobile')
ua.list_entries('edge', channel='beta')  # full metadata entries
```

## ▶️ How to Run
### Windows
```cmd
cd case_after
run_test.bat
```

### macOS/Linux
```bash
cd case_after
python auto_test_generated.py  # primary verification
python test_edge_version.py    # optional demo output
```

## ✅ Verification Criteria (auto_test_generated.py)
- All Edge `major_version` values **≥ 114**.
- Structured entries include required metadata fields.
- Filtering by `min_version`, `os_family`, `device_type`, `channel` works.
- Logs written to `logs/test_run.log` with PASS/FAIL summary.

## ℹ️ Notes
- Schema remains flexible; if you add more browsers, keep the same entry shape.
- Legacy string-only entries are normalized with best-effort version extraction.
- Data sources cited (e.g., StatCounter) are indicative; adjust as needed for production datasets.

