@echo off
REM Test runner for AI Learning Companion (Windows)

setlocal enabledelayedexpansion

echo.
echo ============================================================
echo    AI Learning Companion - Test Runner
echo ============================================================
echo.

REM Parse arguments
set "RUN_COVERAGE=0"
set "RUN_VERBOSE=0"
set "RUN_HTML=0"
set "TEST_MARKER="
set "SPECIFIC_TEST="

:parse_args
if "%~1"=="" goto :end_parse
if /i "%~1"=="--coverage" set "RUN_COVERAGE=1"
if /i "%~1"=="-c" set "RUN_COVERAGE=1"
if /i "%~1"=="--verbose" set "RUN_VERBOSE=1"
if /i "%~1"=="-v" set "RUN_VERBOSE=1"
if /i "%~1"=="--html" set "RUN_HTML=1"
if /i "%~1"=="--unit" set "TEST_MARKER=unit"
if /i "%~1"=="--integration" set "TEST_MARKER=integration"
if /i "%~1"=="--fast" set "TEST_MARKER=not slow"
if /i "%~1"=="--help" goto :show_help
if /i "%~1"=="-h" goto :show_help
shift
goto :parse_args

:end_parse

REM Check if pytest is available
where pytest >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [91mError: pytest not found[0m
    echo Please install: pip install pytest pytest-cov
    exit /b 1
)

REM Build pytest command
set "PYTEST_CMD=pytest tests/"

if %RUN_VERBOSE%==1 (
    set "PYTEST_CMD=!PYTEST_CMD! -vv"
) else (
    set "PYTEST_CMD=!PYTEST_CMD! -v"
)

if not "!TEST_MARKER!"=="" (
    set "PYTEST_CMD=!PYTEST_CMD! -m !TEST_MARKER!"
)

if %RUN_COVERAGE%==1 (
    set "PYTEST_CMD=!PYTEST_CMD! --cov=learningcompanion --cov-report=term-missing"
    if %RUN_HTML%==1 (
        set "PYTEST_CMD=!PYTEST_CMD! --cov-report=html"
    )
)

echo Configuration:
echo   Coverage: %RUN_COVERAGE%
echo   Verbose: %RUN_VERBOSE%
if not "!TEST_MARKER!"=="" echo   Marker: !TEST_MARKER!
echo.

echo Running: !PYTEST_CMD!
echo.

REM Run tests
call !PYTEST_CMD!
set "TEST_RESULT=%ERRORLEVEL%"

echo.
if %TEST_RESULT%==0 (
    echo [92m============================================================[0m
    echo [92m   All tests passed successfully![0m
    echo [92m============================================================[0m
    
    if %RUN_HTML%==1 (
        echo.
        echo HTML report: htmlcov\index.html
        echo Open with: start htmlcov\index.html
    )
) else (
    echo [91m============================================================[0m
    echo [91m   Some tests failed[0m
    echo [91m============================================================[0m
)
echo.

exit /b %TEST_RESULT%

:show_help
echo Usage: run_tests.bat [OPTIONS]
echo.
echo Options:
echo   --coverage, -c    Run with coverage report
echo   --verbose, -v     Verbose output
echo   --html           Generate HTML coverage report
echo   --unit           Run only unit tests
echo   --integration    Run only integration tests
echo   --fast           Exclude slow tests
echo   --help, -h       Show this help
echo.
echo Examples:
echo   run_tests.bat --coverage
echo   run_tests.bat --unit --verbose
echo   run_tests.bat --coverage --html
exit /b 0