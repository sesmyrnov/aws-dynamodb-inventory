#!/bin/bash

#
# AWS DynamoDB Inventory Script - Bash Wrapper
# This script provides a convenient wrapper to run the DynamoDB inventory Python script
#

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_SCRIPT="${SCRIPT_DIR}/dynamodb_inventory.py"

# Function to print colored messages
print_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed. Please install Python 3 to run this script."
    exit 1
fi

# Check if boto3 is installed
if ! python3 -c "import boto3" 2>/dev/null; then
    print_warning "boto3 library is not installed."
    print_info "Installing boto3 (user-level installation)..."
    pip3 install --user boto3 || {
        print_error "Failed to install boto3. Please install it manually with: pip3 install --user boto3"
        exit 1
    }
fi

# Check if AWS credentials are configured
# Using a safer method that checks for configuration without exposing credentials
if ! python3 -c "import boto3; import sys; session = boto3.Session(); creds = session.get_credentials(); sys.exit(0 if creds else 1)" 2>/dev/null; then
    print_error "AWS credentials are not configured."
    print_info "Please configure AWS credentials using one of the following methods:"
    print_info "  1. AWS CLI: aws configure"
    print_info "  2. Environment variables: AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY"
    print_info "  3. IAM role (if running on EC2)"
    exit 1
fi

print_info "Starting DynamoDB inventory scan..."
print_info "This may take several minutes depending on the number of regions and tables."
echo ""

# Run the Python script with all passed arguments
python3 "${PYTHON_SCRIPT}" "$@"

exit_code=$?

if [ $exit_code -eq 0 ]; then
    echo ""
    print_info "Inventory completed successfully!"
else
    echo ""
    print_error "Inventory failed with exit code ${exit_code}"
fi

exit $exit_code
