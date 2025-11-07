# Example Usage Guide

This file demonstrates various ways to use the DynamoDB inventory script.

## Basic Usage Examples

### 1. Default Usage (All Regions, Both Formats)
```bash
# Linux/macOS
./run_inventory.sh

# Windows
run_inventory.bat

# PowerShell
.\run_inventory.ps1

# Direct Python
python3 dynamodb_inventory.py
```

This will:
- Scan all AWS regions
- Create `dynamodb_inventory.json` with detailed table information
- Create `dynamodb_inventory.csv` with summary information

### 2. JSON Output Only
```bash
./run_inventory.sh --json-only --output-json my_tables.json
```

### 3. CSV Output Only
```bash
./run_inventory.sh --csv-only --output-csv my_summary.csv
```

### 4. Specific Regions
```bash
# Scan only US regions
./run_inventory.sh --regions us-east-1 us-east-2 us-west-1 us-west-2

# Scan only production regions
./run_inventory.sh --regions eu-west-1 ap-southeast-1 --output-json prod_tables.json
```

### 5. Custom Filenames
```bash
./run_inventory.sh \
  --output-json "inventory-$(date +%Y%m%d).json" \
  --output-csv "inventory-$(date +%Y%m%d).csv"
```

## Expected Output

### Console Output Example
```
======================================================================
AWS DynamoDB Inventory Script
======================================================================
Scanning 16 AWS regions for DynamoDB tables...
[1/16] Scanning region: ap-northeast-1
  No tables found in ap-northeast-1
[2/16] Scanning region: ap-northeast-2
  No tables found in ap-northeast-2
[3/16] Scanning region: us-east-1
  Found 3 table(s) in us-east-1
    Processing table: Users
    Processing table: Products
    Processing table: Orders
[4/16] Scanning region: us-west-2
  Found 1 table(s) in us-west-2
    Processing table: Analytics

======================================================================
Inventory complete: Found 4 table(s)
======================================================================

Inventory saved to dynamodb_inventory.json
Inventory saved to dynamodb_inventory.csv

Done!
```

### JSON Output Sample
```json
{
  "timestamp": "2025-11-07T19:00:00.000000",
  "total_tables": 4,
  "tables": [
    {
      "Region": "us-east-1",
      "TableName": "Users",
      "TableArn": "arn:aws:dynamodb:us-east-1:123456789012:table/Users",
      "TableStatus": "ACTIVE",
      "CreationDateTime": "2025-01-15T10:30:00",
      "ItemCount": 50000,
      "TableSizeBytes": 10485760,
      "BillingModeSummary": "PAY_PER_REQUEST",
      "ProvisionedThroughput": {
        "ReadCapacityUnits": 0,
        "WriteCapacityUnits": 0
      },
      "KeySchema": [
        {
          "AttributeName": "userId",
          "KeyType": "HASH"
        }
      ],
      "AttributeDefinitions": [
        {
          "AttributeName": "userId",
          "AttributeType": "S"
        },
        {
          "AttributeName": "email",
          "AttributeType": "S"
        }
      ],
      "GlobalSecondaryIndexes": [
        {
          "IndexName": "EmailIndex",
          "IndexStatus": "ACTIVE",
          "KeySchema": [
            {
              "AttributeName": "email",
              "KeyType": "HASH"
            }
          ],
          "Projection": {
            "ProjectionType": "ALL"
          },
          "ProvisionedThroughput": {
            "ReadCapacityUnits": 0,
            "WriteCapacityUnits": 0
          }
        }
      ],
      "LocalSecondaryIndexes": [],
      "StreamSpecification": {
        "StreamEnabled": true,
        "StreamViewType": "NEW_AND_OLD_IMAGES"
      },
      "SSEDescription": {
        "Status": "ENABLED",
        "SSEType": "KMS"
      },
      "PointInTimeRecoveryEnabled": true,
      "Tags": [
        {
          "Key": "Environment",
          "Value": "Production"
        },
        {
          "Key": "Application",
          "Value": "UserManagement"
        }
      ]
    }
  ]
}
```

### CSV Output Sample
```csv
Region,TableName,TableArn,TableStatus,CreationDateTime,ItemCount,TableSizeBytes,BillingModeSummary,ReadCapacityUnits,WriteCapacityUnits,GlobalSecondaryIndexCount,LocalSecondaryIndexCount,StreamEnabled,SSEEnabled,PointInTimeRecoveryEnabled,TagCount
us-east-1,Users,arn:aws:dynamodb:us-east-1:123456789012:table/Users,ACTIVE,2025-01-15T10:30:00,50000,10485760,PAY_PER_REQUEST,0,0,1,0,True,True,True,2
us-east-1,Products,arn:aws:dynamodb:us-east-1:123456789012:table/Products,ACTIVE,2025-02-01T14:20:00,25000,5242880,PROVISIONED,100,50,2,0,False,True,True,3
us-east-1,Orders,arn:aws:dynamodb:us-east-1:123456789012:table/Orders,ACTIVE,2025-02-10T09:15:00,100000,20971520,PAY_PER_REQUEST,0,0,0,1,True,False,False,1
us-west-2,Analytics,arn:aws:dynamodb:us-west-2:123456789012:table/Analytics,ACTIVE,2025-03-01T16:45:00,1000000,104857600,PAY_PER_REQUEST,0,0,3,0,True,True,True,5
```

## Integration Examples

### Automated Daily Inventory
```bash
#!/bin/bash
# daily_inventory.sh

DATE=$(date +%Y%m%d)
OUTPUT_DIR="/var/backups/dynamodb-inventory"

mkdir -p "$OUTPUT_DIR"

./run_inventory.sh \
  --output-json "$OUTPUT_DIR/inventory-$DATE.json" \
  --output-csv "$OUTPUT_DIR/inventory-$DATE.csv"

# Keep only last 30 days
find "$OUTPUT_DIR" -name "inventory-*.json" -mtime +30 -delete
find "$OUTPUT_DIR" -name "inventory-*.csv" -mtime +30 -delete
```

### Cron Job Example
```cron
# Run daily at 2 AM
0 2 * * * /path/to/aws-dynamodb-inventory/run_inventory.sh --output-json /var/log/inventory-$(date +\%Y\%m\%d).json
```

### CI/CD Pipeline Integration
```yaml
# GitHub Actions example
name: DynamoDB Inventory
on:
  schedule:
    - cron: '0 0 * * 0'  # Weekly on Sunday

jobs:
  inventory:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Configure AWS Credentials
        uses: aws-actions/configure-aws-credentials@v1
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: us-east-1
      - name: Run Inventory
        run: |
          pip install -r requirements.txt
          python3 dynamodb_inventory.py
      - name: Upload Results
        uses: actions/upload-artifact@v2
        with:
          name: dynamodb-inventory
          path: |
            dynamodb_inventory.json
            dynamodb_inventory.csv
```

## Filtering and Analysis

### Using jq to Filter JSON Output
```bash
# Get only tables in ACTIVE status
jq '.tables[] | select(.TableStatus == "ACTIVE")' dynamodb_inventory.json

# Get tables with more than 100GB
jq '.tables[] | select(.TableSizeBytes > 107374182400)' dynamodb_inventory.json

# List all table names by region
jq -r '.tables[] | "\(.Region): \(.TableName)"' dynamodb_inventory.json

# Count tables by billing mode
jq -r '.tables | group_by(.BillingModeSummary) | map({mode: .[0].BillingModeSummary, count: length})' dynamodb_inventory.json
```

### Using csvkit to Analyze CSV Output
```bash
# Sort by table size
csvsort -c TableSizeBytes dynamodb_inventory.csv | tail -10

# Get tables without Point-in-Time Recovery
csvgrep -c PointInTimeRecoveryEnabled -m False dynamodb_inventory.csv

# Calculate total storage used
csvstat -c TableSizeBytes dynamodb_inventory.csv
```
