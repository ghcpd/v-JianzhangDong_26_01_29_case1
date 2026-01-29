# Case After - Updated Edge Browser Data

## Summary
The Edge browser data in browsers.json is updated to modern Chromium-based Edge versions (114+), and the data format now includes useful metadata (version, OS info, usage percentage).

## Project Structure
```
case_before/
├── src/
│   └── fake_useragent/
│       ├── __init__.py           # Package initialization
│       ├── fake.py               # FakeUserAgent class
│       └── data/
│           ├── __init__.py
│           └── browsers.json     # Browser data (OUTDATED Edge versions)
├── test_edge_version.py          # Test script to demonstrate the issue
├── run_test.bat                  # Windows batch file to run test
└── README.md
```

## File Changed
- `src/fake_useragent/data/browsers.json`

## Current State
- Edge versions: 114+ (Chromium-based Edge, `Edg/<version>`)
- Data format: Schema v2 with `entries[]` objects including `user_agent`, `version`, `os`, and `usage_pct`

## Notes
`FakeUserAgent._get_browser_list('edge')` still returns a simple list of user agent strings for backward compatibility.

## How to Run the Test

### On Windows:
```cmd
cd case_before
run_test.bat
```

### On macOS/Linux:
```bash
cd case_before
python test_edge_version.py
```

### Expected Output:
The test will show Edge versions >= 114.

## Related GitHub Issue
Issue states: "The version of the edge browser in browsers.json is too old. Where else is anyone using the 18.19582 Edge browser these days. Suggest you update the browser version in browsers.json"
