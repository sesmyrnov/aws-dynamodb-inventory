@echo off
REM
REM AWS DynamoDB Inventory Script - Windows Batch Wrapper
REM This script provides a convenient wrapper to run the DynamoDB inventory Python script
REM

setlocal enabledelayedexpansion

REM Get script directory
set "SCRIPT_DIR=%~dp0"
set "PYTHON_SCRIPT=%SCRIPT_DIR%dynamodb_inventory.py"

REM Check if Python is installed
where python >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    REM Check if it's Python 3
    python --version 2>&1 | findstr /C:"Python 3." >nul
    if !ERRORLEVEL! EQU 0 (
        set "PYTHON_CMD=python"
        goto :python_found
    )
)

REM Try python3 command
where python3 >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    set "PYTHON_CMD=python3"
    goto :python_found
)

echo [ERROR] Python 3 is not installed. Please install Python 3 to run this script.
echo [INFO] Download Python from: https://www.python.org/downloads/
exit /b 1

:python_found
echo [INFO] Using Python: !PYTHON_CMD!

REM Check if boto3 is installed
!PYTHON_CMD! -c "import boto3" >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [WARNING] boto3 library is not installed.
    echo [INFO] Installing boto3 (user-level installation)...
    !PYTHON_CMD! -m pip install --user boto3
    if !ERRORLEVEL! NEQ 0 (
        echo [ERROR] Failed to install boto3. Please install it manually with: pip install --user boto3
        exit /b 1
    )
)

REM Check if AWS credentials are configured
REM Using a safer method that checks for configuration without exposing credentials
!PYTHON_CMD! -c "import boto3; import sys; session = boto3.Session(); creds = session.get_credentials(); sys.exit(0 if creds else 1)" >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] AWS credentials are not configured.
    echo [INFO] Please configure AWS credentials using one of the following methods:
    echo [INFO]   1. AWS CLI: aws configure
    echo [INFO]   2. Environment variables: AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY
    echo [INFO]   3. AWS credentials file: %%USERPROFILE%%\.aws\credentials
    exit /b 1
)

echo [INFO] Starting DynamoDB inventory scan...
echo [INFO] This may take several minutes depending on the number of regions and tables.
echo.

REM Run the Python script with all passed arguments
!PYTHON_CMD! "%PYTHON_SCRIPT%" %*

set EXIT_CODE=!ERRORLEVEL!

if !EXIT_CODE! EQU 0 (
    echo.
    echo [INFO] Inventory completed successfully!
) else (
    echo.
    echo [ERROR] Inventory failed with exit code !EXIT_CODE!
)

exit /b !EXIT_CODE!
