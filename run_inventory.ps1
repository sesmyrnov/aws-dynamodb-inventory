#
# AWS DynamoDB Inventory Script - PowerShell Wrapper
# This script provides a convenient wrapper to run the DynamoDB inventory Python script
#

# Set error action preference
$ErrorActionPreference = "Stop"

# Get script directory
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$PythonScript = Join-Path $ScriptDir "dynamodb_inventory.py"

# Function to print colored messages
function Write-InfoMessage {
    param([string]$Message)
    Write-Host "[INFO] $Message" -ForegroundColor Green
}

function Write-WarningMessage {
    param([string]$Message)
    Write-Host "[WARNING] $Message" -ForegroundColor Yellow
}

function Write-ErrorMessage {
    param([string]$Message)
    Write-Host "[ERROR] $Message" -ForegroundColor Red
}

# Check if Python 3 is installed
$pythonCmd = $null
if (Get-Command python -ErrorAction SilentlyContinue) {
    $pythonVersion = python --version 2>&1
    if ($pythonVersion -match "Python 3\.") {
        $pythonCmd = "python"
    }
}

if (-not $pythonCmd -and (Get-Command python3 -ErrorAction SilentlyContinue)) {
    $pythonCmd = "python3"
}

if (-not $pythonCmd) {
    Write-ErrorMessage "Python 3 is not installed. Please install Python 3 to run this script."
    Write-InfoMessage "Download Python from: https://www.python.org/downloads/"
    exit 1
}

Write-InfoMessage "Using Python: $pythonCmd"

# Check if boto3 is installed
$boto3Check = & $pythonCmd -c "import boto3" 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-WarningMessage "boto3 library is not installed."
    Write-InfoMessage "Installing boto3 (user-level installation)..."
    
    try {
        & $pythonCmd -m pip install --user boto3
        if ($LASTEXITCODE -ne 0) {
            throw "pip install failed"
        }
    }
    catch {
        Write-ErrorMessage "Failed to install boto3. Please install it manually with: pip install --user boto3"
        exit 1
    }
}

# Check if AWS credentials are configured
# Using a safer method that checks for configuration without exposing credentials
$credsCheck = & $pythonCmd -c "import boto3; import sys; session = boto3.Session(); creds = session.get_credentials(); sys.exit(0 if creds else 1)" 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-ErrorMessage "AWS credentials are not configured."
    Write-InfoMessage "Please configure AWS credentials using one of the following methods:"
    Write-InfoMessage "  1. AWS CLI: aws configure"
    Write-InfoMessage "  2. Environment variables: AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY"
    Write-InfoMessage "  3. AWS credentials file: ~/.aws/credentials"
    exit 1
}

Write-InfoMessage "Starting DynamoDB inventory scan..."
Write-InfoMessage "This may take several minutes depending on the number of regions and tables."
Write-Host ""

# Run the Python script with all passed arguments
& $pythonCmd $PythonScript $args

$exitCode = $LASTEXITCODE

if ($exitCode -eq 0) {
    Write-Host ""
    Write-InfoMessage "Inventory completed successfully!"
}
else {
    Write-Host ""
    Write-ErrorMessage "Inventory failed with exit code $exitCode"
}

exit $exitCode
