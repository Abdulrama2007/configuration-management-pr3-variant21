@echo off
setlocal
cd /d "%~dp0"
title Practice 3 - Variant 21
set "PYTHON_CMD="
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
if not errorlevel 1 set "PYTHON_CMD=py -3"
if defined PYTHON_CMD goto python_found
python -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
if not errorlevel 1 set "PYTHON_CMD=python"
if defined PYTHON_CMD goto python_found
echo Python 3.10 or newer was not found.
echo Install Python from https://www.python.org/downloads/windows/
echo Enable "Add Python to PATH" during installation.
echo Then open this file again.
goto failed

:python_found
if not exist "src\__main__.py" goto unpack_error
if not exist "examples\vector1.asm" goto unpack_error
echo Using: %PYTHON_CMD%
%PYTHON_CMD% --version
echo.
echo Running all 18 tests...
%PYTHON_CMD% -m unittest discover -s tests -v
if errorlevel 1 goto failed
echo.
echo Running specification checks and all examples...
%PYTHON_CMD% -m src.demo
if errorlevel 1 goto failed
echo.
echo SUCCESS: all tests and examples completed.
echo JSON results are saved in the results folder.
echo Press any key to close this window.
pause >nul
exit /b 0

:unpack_error
echo Project files were not found.
echo Extract the ENTIRE ZIP first, then run run.bat from the extracted folder.
goto failed

:failed
echo.
echo START FAILED. Please send a screenshot of this whole window.
echo Press any key to close this window.
pause >nul
exit /b 1
