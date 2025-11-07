# AWS DynamoDB Inventory

A Python-based script to inventory all AWS DynamoDB tables across all regions. This tool collects detailed information about table configurations, indexes, and settings, and exports the data in JSON and CSV formats.

## Features

- **Multi-Region Support**: Automatically scans all AWS regions for DynamoDB tables
- **Comprehensive Details**: Collects extensive information about each table including:
  - Table metadata (name, ARN, status, creation date)
  - Table size and item count
  - Billing mode and provisioned throughput
  - Key schema and attribute definitions
  - Global and Local Secondary Indexes
  - Stream configuration
  - Server-Side Encryption (SSE) settings
  - Point-in-Time Recovery (PITR) status
  - Resource tags
- **Multiple Output Formats**: Supports both JSON and CSV output formats
- **Cross-Platform**: Includes wrapper scripts for Linux/macOS (Bash), Windows (Batch), and PowerShell

## Prerequisites

- Python 3.6 or higher
- AWS credentials configured with appropriate permissions
- `boto3` Python library (will be installed automatically by wrapper scripts)

### Required AWS Permissions

The script requires the following IAM permissions:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "dynamodb:ListTables",
        "dynamodb:DescribeTable",
        "dynamodb:DescribeContinuousBackups",
        "dynamodb:ListTagsOfResource",
        "ec2:DescribeRegions"
      ],
      "Resource": "*"
    }
  ]
}
```

## Installation

1. Clone this repository:
   ```bash
   git clone https://github.com/sesmyrnov/aws-dynamodb-inventory.git
   cd aws-dynamodb-inventory
   ```

2. Install dependencies (if not using wrapper scripts):
   ```bash
   pip3 install boto3
   ```

3. Configure AWS credentials using one of the following methods:
   - **AWS CLI**: `aws configure`
   - **Environment variables**: Set `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`
   - **AWS credentials file**: Create `~/.aws/credentials`
   - **IAM role**: If running on an EC2 instance with an IAM role

## Usage

### Using Wrapper Scripts (Recommended)

The wrapper scripts automatically check for dependencies and AWS credentials before running the inventory.

#### Linux/macOS (Bash)

```bash
# Run with default settings (generates both JSON and CSV)
./run_inventory.sh

# Generate only JSON output
./run_inventory.sh --json-only

# Generate only CSV output
./run_inventory.sh --csv-only

# Specify custom output filenames
./run_inventory.sh --output-json my_tables.json --output-csv my_tables.csv

# Scan specific regions only
./run_inventory.sh --regions us-east-1 us-west-2
```

#### Windows (Batch)

```cmd
REM Run with default settings (generates both JSON and CSV)
run_inventory.bat

REM Generate only JSON output
run_inventory.bat --json-only

REM Specify custom output filenames
run_inventory.bat --output-json my_tables.json --output-csv my_tables.csv

REM Scan specific regions only
run_inventory.bat --regions us-east-1 us-west-2
```

#### PowerShell

```powershell
# Run with default settings (generates both JSON and CSV)
.\run_inventory.ps1

# Generate only JSON output
.\run_inventory.ps1 --json-only

# Specify custom output filenames
.\run_inventory.ps1 --output-json my_tables.json --output-csv my_tables.csv

# Scan specific regions only
.\run_inventory.ps1 --regions us-east-1 us-west-2
```

### Direct Python Execution

```bash
# Run with default settings
python3 dynamodb_inventory.py

# Show help and all options
python3 dynamodb_inventory.py --help

# Generate only JSON output
python3 dynamodb_inventory.py --json-only

# Generate only CSV output
python3 dynamodb_inventory.py --csv-only

# Specify custom output filenames
python3 dynamodb_inventory.py --output-json my_tables.json --output-csv my_tables.csv

# Scan specific regions only
python3 dynamodb_inventory.py --regions us-east-1 us-west-2 eu-west-1
```

## Command-Line Options

| Option | Description | Default |
|--------|-------------|---------|
| `--output-json FILE` | Output filename for JSON format | `dynamodb_inventory.json` |
| `--output-csv FILE` | Output filename for CSV format | `dynamodb_inventory.csv` |
| `--regions REGION [REGION ...]` | Specific AWS regions to scan | All regions |
| `--json-only` | Generate only JSON output | Both formats |
| `--csv-only` | Generate only CSV output | Both formats |
| `--help` | Show help message and exit | - |

## Output Format

### JSON Output

The JSON output includes:
- Timestamp of the inventory run
- Total count of tables found
- Detailed information for each table with full metadata

Example structure:
```json
{
  "timestamp": "2025-11-07T19:00:00.000000",
  "total_tables": 2,
  "tables": [
    {
      "Region": "us-east-1",
      "TableName": "MyTable",
      "TableArn": "arn:aws:dynamodb:us-east-1:123456789012:table/MyTable",
      "TableStatus": "ACTIVE",
      "CreationDateTime": "2025-01-01T00:00:00",
      "ItemCount": 1000,
      "TableSizeBytes": 10240,
      "BillingModeSummary": "PAY_PER_REQUEST",
      "ProvisionedThroughput": {
        "ReadCapacityUnits": 0,
        "WriteCapacityUnits": 0
      },
      "GlobalSecondaryIndexes": [...],
      "LocalSecondaryIndexes": [...],
      "StreamSpecification": {...},
      "SSEDescription": {...},
      "PointInTimeRecoveryEnabled": true,
      "Tags": [...]
    }
  ]
}
```

### CSV Output

The CSV output provides a summary view with the following columns:
- Region
- TableName
- TableArn
- TableStatus
- CreationDateTime
- ItemCount
- TableSizeBytes
- BillingModeSummary
- ReadCapacityUnits
- WriteCapacityUnits
- GlobalSecondaryIndexCount
- LocalSecondaryIndexCount
- StreamEnabled
- SSEEnabled
- PointInTimeRecoveryEnabled
- TagCount

## Examples

### Example 1: Full inventory of all regions

```bash
./run_inventory.sh
```

This will:
- Scan all AWS regions
- Generate `dynamodb_inventory.json` with detailed information
- Generate `dynamodb_inventory.csv` with summary information

### Example 2: Inventory specific regions in JSON format only

```bash
./run_inventory.sh --regions us-east-1 eu-west-1 --json-only --output-json production_tables.json
```

### Example 3: Quick CSV summary

```bash
./run_inventory.sh --csv-only --output-csv summary.csv
```

## Troubleshooting

### "AWS credentials are not configured"

Ensure you have configured AWS credentials. Run `aws configure` or set the appropriate environment variables.

### "Permission denied" error on Linux/macOS

Make the script executable:
```bash
chmod +x run_inventory.sh
```

### "boto3 library is not installed"

The wrapper scripts should install boto3 automatically. If this fails, install it manually:
```bash
pip3 install boto3
```

### Script runs but finds no tables

- Verify you have DynamoDB tables in at least one region
- Check that your AWS credentials have the required permissions
- Try scanning a specific region where you know tables exist

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is open source and available under the MIT License.

## Support

For issues, questions, or contributions, please open an issue on the GitHub repository.
