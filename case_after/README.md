# Case After - Updated Edge Browser Version

## Fix Applied
Updated Edge browser versions in browsers.json to current versions (114.0, 115.0).

## Project Structure
```
case_after/
├── src/
│   └── fake_useragent/
│       ├── __init__.py           # Package initialization
│       ├── fake.py               # FakeUserAgent class (updated to handle JSONL)
│       └── data/
│           ├── __init__.py
│           └── browsers.json     # Browser data (UPDATED Edge versions)
├── test_edge_version.py          # Test script to verify the fix
├── run_test.bat                  # Windows batch file to run test
└── README.md
```

## Files Changed
1. `src/fake_useragent/data/browsers.json` - Updated data with current Edge versions
2. `src/fake_useragent/fake.py` - Updated `_load_data()` method to parse JSONL format

## New State
- Edge versions: 114.0, 115.0 (current as of 2023)
- Data format: Changed to structured JSON Lines format with metadata including:
  - `percent`: Usage percentage
  - `useragent`: User agent string
  - `system`: System description
  - `browser`: Browser name
  - `version`: Browser version number
  - `os`: Operating system

## Changes Summary
1. Updated Edge browser versions from 18.x to 114.0/115.0
2. Changed data format from simple array to structured objects with usage statistics
3. Added metadata fields for better categorization and analysis
4. Updated code to handle new JSONL format

## How to Run the Test

### On Windows:
```cmd
cd case_after
run_test.bat
```

### On macOS/Linux:
```bash
cd case_after
python test_edge_version.py
```

### Expected Output:
The test will show that Edge versions have been updated to 114.0 and 115.0, and now includes structured metadata.

## Example Entry
```json
{
  "percent": 1.4,
  "useragent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36 Edg/114.0.1823.67",
  "system": "Edge 114.0 Win10",
  "browser": "edge",
  "version": 114.0,
  "os": "win10"
}
```
