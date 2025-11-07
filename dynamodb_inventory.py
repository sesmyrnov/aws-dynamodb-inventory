#!/usr/bin/env python3
"""
AWS DynamoDB Inventory Script

This script inventories all DynamoDB tables across all AWS regions,
collecting detailed information about configurations, indexes, and settings.
Supports output in JSON and CSV formats.
"""

import boto3
import json
import csv
import argparse
import sys
from datetime import datetime
from typing import List, Dict, Any


def get_all_regions() -> List[str]:
    """Get list of all AWS regions that support DynamoDB."""
    try:
        ec2_client = boto3.client('ec2', region_name='us-east-1')
        response = ec2_client.describe_regions()
        regions = [region['RegionName'] for region in response['Regions']]
        return sorted(regions)
    except Exception as e:
        print(f"Error fetching regions: {e}", file=sys.stderr)
        # Fallback to comprehensive list of regions if API call fails
        # Note: This list should be updated periodically as AWS adds new regions
        return [
            'af-south-1', 'ap-east-1', 'ap-northeast-1', 'ap-northeast-2',
            'ap-northeast-3', 'ap-south-1', 'ap-south-2', 'ap-southeast-1',
            'ap-southeast-2', 'ap-southeast-3', 'ap-southeast-4', 'ca-central-1',
            'eu-central-1', 'eu-central-2', 'eu-north-1', 'eu-south-1',
            'eu-south-2', 'eu-west-1', 'eu-west-2', 'eu-west-3',
            'il-central-1', 'me-central-1', 'me-south-1', 'sa-east-1',
            'us-east-1', 'us-east-2', 'us-west-1', 'us-west-2'
        ]


def get_table_details(dynamodb_client, table_name: str) -> Dict[str, Any]:
    """Get detailed information about a DynamoDB table."""
    try:
        response = dynamodb_client.describe_table(TableName=table_name)
        table = response['Table']
        
        # Extract relevant information
        details = {
            'TableName': table.get('TableName'),
            'TableArn': table.get('TableArn'),
            'TableStatus': table.get('TableStatus'),
            'CreationDateTime': table.get('CreationDateTime').isoformat() if table.get('CreationDateTime') else None,
            'ItemCount': table.get('ItemCount', 0),
            'TableSizeBytes': table.get('TableSizeBytes', 0),
            'BillingModeSummary': table.get('BillingModeSummary', {}).get('BillingMode', 'N/A'),
            'ProvisionedThroughput': {
                'ReadCapacityUnits': table.get('ProvisionedThroughput', {}).get('ReadCapacityUnits', 0),
                'WriteCapacityUnits': table.get('ProvisionedThroughput', {}).get('WriteCapacityUnits', 0),
            },
            'KeySchema': table.get('KeySchema', []),
            'AttributeDefinitions': table.get('AttributeDefinitions', []),
            'GlobalSecondaryIndexes': [],
            'LocalSecondaryIndexes': [],
            'StreamSpecification': table.get('StreamSpecification', {}),
            'SSEDescription': table.get('SSEDescription', {}),
            'PointInTimeRecoveryEnabled': False,
            'Tags': []
        }
        
        # Global Secondary Indexes
        if 'GlobalSecondaryIndexes' in table:
            for gsi in table['GlobalSecondaryIndexes']:
                details['GlobalSecondaryIndexes'].append({
                    'IndexName': gsi.get('IndexName'),
                    'IndexStatus': gsi.get('IndexStatus'),
                    'KeySchema': gsi.get('KeySchema', []),
                    'Projection': gsi.get('Projection', {}),
                    'ProvisionedThroughput': {
                        'ReadCapacityUnits': gsi.get('ProvisionedThroughput', {}).get('ReadCapacityUnits', 0),
                        'WriteCapacityUnits': gsi.get('ProvisionedThroughput', {}).get('WriteCapacityUnits', 0),
                    }
                })
        
        # Local Secondary Indexes
        if 'LocalSecondaryIndexes' in table:
            for lsi in table['LocalSecondaryIndexes']:
                details['LocalSecondaryIndexes'].append({
                    'IndexName': lsi.get('IndexName'),
                    'KeySchema': lsi.get('KeySchema', []),
                    'Projection': lsi.get('Projection', {})
                })
        
        # Point-in-Time Recovery
        try:
            pitr_response = dynamodb_client.describe_continuous_backups(TableName=table_name)
            details['PointInTimeRecoveryEnabled'] = pitr_response.get(
                'ContinuousBackupsDescription', {}
            ).get('PointInTimeRecoveryDescription', {}).get('PointInTimeRecoveryStatus') == 'ENABLED'
        except Exception:
            pass
        
        # Tags
        try:
            tags_response = dynamodb_client.list_tags_of_resource(ResourceArn=table['TableArn'])
            details['Tags'] = tags_response.get('Tags', [])
        except Exception:
            pass
        
        return details
    except Exception as e:
        # Log error without full exception details to avoid potential sensitive data exposure
        print(f"Error getting details for table {table_name}: Access denied or table unavailable", file=sys.stderr)
        # Return a basic error structure instead of None to track failures
        return {
            'TableName': table_name,
            'Error': 'Access denied or table unavailable',
            'TableStatus': 'ERROR'
        }


def inventory_dynamodb_tables(regions: List[str] = None) -> List[Dict[str, Any]]:
    """Inventory all DynamoDB tables across specified regions."""
    if regions is None:
        regions = get_all_regions()
    
    inventory = []
    total_regions = len(regions)
    
    print(f"Scanning {total_regions} AWS regions for DynamoDB tables...")
    
    for idx, region in enumerate(regions, 1):
        print(f"[{idx}/{total_regions}] Scanning region: {region}", flush=True)
        
        try:
            dynamodb_client = boto3.client('dynamodb', region_name=region)
            
            # List all tables in the region
            paginator = dynamodb_client.get_paginator('list_tables')
            table_names = []
            
            for page in paginator.paginate():
                table_names.extend(page.get('TableNames', []))
            
            if table_names:
                print(f"  Found {len(table_names)} table(s) in {region}")
                
                for table_name in table_names:
                    print(f"    Processing table: {table_name}")
                    details = get_table_details(dynamodb_client, table_name)
                    
                    # Only add if not an error
                    if details and details.get('TableStatus') != 'ERROR':
                        details['Region'] = region
                        inventory.append(details)
                    elif details:
                        # Log error without full details to avoid potential sensitive data exposure
                        print(f"    Skipping table {table_name} due to access or permission error", file=sys.stderr)
            else:
                print(f"  No tables found in {region}")
                
        except Exception as e:
            print(f"  Error scanning region {region}: {e}", file=sys.stderr)
            continue
    
    return inventory


def save_to_json(inventory: List[Dict[str, Any]], filename: str):
    """Save inventory to JSON file."""
    try:
        with open(filename, 'w') as f:
            json.dump({
                'timestamp': datetime.now().isoformat(),
                'total_tables': len(inventory),
                'tables': inventory
            }, f, indent=2, default=str)
        print(f"\nInventory saved to {filename}")
    except Exception as e:
        print(f"Error saving JSON file: {e}", file=sys.stderr)


def save_to_csv(inventory: List[Dict[str, Any]], filename: str):
    """Save inventory to CSV file."""
    try:
        if not inventory:
            print("No data to save to CSV", file=sys.stderr)
            return
        
        # Define CSV columns
        fieldnames = [
            'Region', 'TableName', 'TableArn', 'TableStatus', 'CreationDateTime',
            'ItemCount', 'TableSizeBytes', 'BillingModeSummary',
            'ReadCapacityUnits', 'WriteCapacityUnits',
            'GlobalSecondaryIndexCount', 'LocalSecondaryIndexCount',
            'StreamEnabled', 'SSEEnabled', 'PointInTimeRecoveryEnabled',
            'TagCount'
        ]
        
        with open(filename, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for table in inventory:
                row = {
                    'Region': table.get('Region'),
                    'TableName': table.get('TableName'),
                    'TableArn': table.get('TableArn'),
                    'TableStatus': table.get('TableStatus'),
                    'CreationDateTime': table.get('CreationDateTime'),
                    'ItemCount': table.get('ItemCount', 0),
                    'TableSizeBytes': table.get('TableSizeBytes', 0),
                    'BillingModeSummary': table.get('BillingModeSummary'),
                    'ReadCapacityUnits': table.get('ProvisionedThroughput', {}).get('ReadCapacityUnits', 0),
                    'WriteCapacityUnits': table.get('ProvisionedThroughput', {}).get('WriteCapacityUnits', 0),
                    'GlobalSecondaryIndexCount': len(table.get('GlobalSecondaryIndexes', [])),
                    'LocalSecondaryIndexCount': len(table.get('LocalSecondaryIndexes', [])),
                    'StreamEnabled': bool(table.get('StreamSpecification', {}).get('StreamEnabled')),
                    'SSEEnabled': table.get('SSEDescription', {}).get('Status') == 'ENABLED' or 
                                 (bool(table.get('SSEDescription', {}).get('SSEType')) and 
                                  table.get('SSEDescription', {}).get('Status') != 'DISABLED'),
                    'PointInTimeRecoveryEnabled': table.get('PointInTimeRecoveryEnabled', False),
                    'TagCount': len(table.get('Tags', []))
                }
                writer.writerow(row)
        
        print(f"Inventory saved to {filename}")
    except Exception as e:
        print(f"Error saving CSV file: {e}", file=sys.stderr)


def main():
    """Main function."""
    parser = argparse.ArgumentParser(
        description='Inventory AWS DynamoDB tables across all regions',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate both JSON and CSV output
  python dynamodb_inventory.py --output-json tables.json --output-csv tables.csv
  
  # Generate only JSON output
  python dynamodb_inventory.py --output-json tables.json
  
  # Scan specific regions only
  python dynamodb_inventory.py --regions us-east-1 us-west-2 --output-json tables.json
        """
    )
    
    parser.add_argument(
        '--output-json',
        dest='json_output',
        help='Output file for JSON format (default: dynamodb_inventory.json)',
        default='dynamodb_inventory.json'
    )
    
    parser.add_argument(
        '--output-csv',
        dest='csv_output',
        help='Output file for CSV format (default: dynamodb_inventory.csv)',
        default='dynamodb_inventory.csv'
    )
    
    parser.add_argument(
        '--regions',
        nargs='+',
        help='Specific regions to scan (default: all regions)',
        default=None
    )
    
    parser.add_argument(
        '--json-only',
        action='store_true',
        help='Generate only JSON output'
    )
    
    parser.add_argument(
        '--csv-only',
        action='store_true',
        help='Generate only CSV output'
    )
    
    args = parser.parse_args()
    
    # Validate arguments
    if args.json_only and args.csv_only:
        print("Error: Cannot specify both --json-only and --csv-only", file=sys.stderr)
        sys.exit(1)
    
    print("=" * 70)
    print("AWS DynamoDB Inventory Script")
    print("=" * 70)
    
    # Run inventory
    inventory = inventory_dynamodb_tables(args.regions)
    
    print("\n" + "=" * 70)
    print(f"Inventory complete: Found {len(inventory)} table(s)")
    print("=" * 70)
    
    # Save output
    if not args.csv_only:
        save_to_json(inventory, args.json_output)
    
    if not args.json_only:
        save_to_csv(inventory, args.csv_output)
    
    print("\nDone!")


if __name__ == '__main__':
    main()
