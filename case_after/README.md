# Case Before - Outdated Edge Browser Version Issue

## Issue Description
The Edge browser version in browsers.json is too old (version 18.19582 from 2018-2019).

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
- Edge version: 18.19582, 18.19577, 18.17720, 18.14383 (outdated)
- Data format: Simple JSON array with "edge" key containing list of user agent strings

## Problem
No one uses Edge version 18.19582 anymore. This data needs to be updated to reflect current browser versions.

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
The test will show that Edge versions in the data are from 2018 (version 18.x), which is severely outdated.

## Related GitHub Issue
Issue states: "The version of the edge browser in browsers.json is too old. Where else is anyone using the 18.19582 Edge browser these days. Suggest you update the browser version in browsers.json"
