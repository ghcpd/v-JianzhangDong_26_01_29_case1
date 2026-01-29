````markdown
# Case After - Modern Edge Data with Metadata

## What Changed
- ✅ Updated Edge data to **modern versions (≥130)**
- ✅ Added **metadata** per entry: `browser`, `user_agent`, `version`, `os`, `os_version`, `device_type`, `usage_percent`, `last_updated`, `source`
- ✅ Extended `FakeUserAgent` to support **filtering, weighting (usage_percent), and compatibility** with old string-only data
- ✅ Added **auto_test_generated.py** writing results to `logs/test_run.log`

## Project Structure
```
case_after/
 src/
    fake_useragent/
        __init__.py             # Package initialization
        fake.py                 # FakeUserAgent with metadata support
        data/
            __init__.py
            browsers.json       # Browser data with metadata (Edge >= 130)
 test_edge_version.py            # Regression test (manual)
 auto_test_generated.py          # Automated verification & logging
 run_test.bat                    # Windows batch file to run auto tests
 README.md
```

## Data Schema (browsers.json)
```json
{
  "edge": [
    {
      "browser": "edge",
      "user_agent": "Mozilla/5.0 ... Edg/131.0.6778.85",
      "version": "131.0.6778.85",
      "os": "Windows 10",
      "os_version": "10",
      "device_type": "desktop",
      "usage_percent": 3.5,
      "last_updated": "2025-12-01",
      "source": "https://gs.statcounter.com/..."
    }
  ],
  "chrome": [...],
  "firefox": [...],
  "safari": [...],
  "opera": [...]
}
```

## FakeUserAgent API (case_after)
- `ua.edge` / `ua.chrome` ...  random UA string (weighted by `usage_percent`)
- `ua.random(browser, min_version='120', os='Windows')`  random UA with filters
- `ua.filter(browser, min_version='114')`  list of metadata entries
- `ua.list(browser, include_metadata=True)`  raw metadata entries

## How to Run Tests

### On Windows
```cmd
cd case_after
run_test.bat
```

### On macOS/Linux
```bash
cd case_after
python auto_test_generated.py
```

### Expected
- **PASS**: Edge versions all **≥114** and metadata present for every entry
- `logs/test_run.log` contains the summary

````
