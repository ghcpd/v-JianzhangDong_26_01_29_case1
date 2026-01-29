@echo off
setlocal
cd /d %~dp0

echo Running verification for case_after (updated Edge data)...
python auto_test_generated.py
set ERR=%ERRORLEVEL%
if not %ERR%==0 (
  echo Auto verification failed with code %ERR%.
  exit /b %ERR%
)

echo.
echo Running demo script test_edge_version.py...
python test_edge_version.py
set ERR=%ERRORLEVEL%
if not %ERR%==0 (
  echo Demo script failed with code %ERR%.
  exit /b %ERR%
)

echo.
echo All checks passed.
exit /b 0
