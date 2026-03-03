#!/usr/bin/env python3
"""
Script to create Lambda function for order lookup.

This script creates:
- Lambda execution role with basic permissions
- Lambda function with order lookup logic
- Mock data for 3 sample orders
- Tool schema for Gateway integration
"""

import boto3
import json
import time
import zipfile
import io

# Configuration
REGION = 'us-west-2'
FUNCTION_NAME = 'OrderLookupFunction'
LAMBDA_ROLE_NAME = 'OrderLookupLambdaRole'

print("=" * 80)
print("LAMBDA FUNCTION SETUP FOR ORDER LOOKUP")
print("=" * 80)
print()
print(f"Region: {REGION}")
print(f"Function Name: {FUNCTION_NAME}")
print()

# Create clients
iam_client = boto3.client('iam')
lambda_client = boto3.client('lambda', region_name=REGION)
sts_client = boto3.client('sts', region_name=REGION)

# Get account ID
account_id = sts_client.get_caller_identity()['Account']
print(f"AWS Account ID: {account_id}")
print()

# ============================================================================
# STEP 1: Create Lambda Execution Role
# ============================================================================
print("Step 1: Creating Lambda execution role...")

lambda_trust_policy = {
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Principal": {
                "Service": "lambda.amazonaws.com"
            },
            "Action": "sts:AssumeRole"
        }
    ]
}

try:
    # Check if role exists
    try:
        role_response = iam_client.get_role(RoleName=LAMBDA_ROLE_NAME)
        lambda_role_arn = role_response['Role']['Arn']
        print(f"⚠️  Role already exists: {lambda_role_arn}")
        print()
    except iam_client.exceptions.NoSuchEntityException:
        # Create role
        role_response = iam_client.create_role(
            RoleName=LAMBDA_ROLE_NAME,
            AssumeRolePolicyDocument=json.dumps(lambda_trust_policy),
            Description='Execution role for OrderLookupFunction Lambda'
        )
        lambda_role_arn = role_response['Role']['Arn']
        print(f"✓ Role created: {lambda_role_arn}")
        
        # Attach basic Lambda execution policy
        iam_client.attach_role_policy(
            RoleName=LAMBDA_ROLE_NAME,
            PolicyArn='arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole'
        )
        print("✓ Attached AWSLambdaBasicExecutionRole policy")
        
        # Wait for role to propagate
        print("Waiting for role to propagate...")
        time.sleep(10)
        print("✓ Role ready")
        print()
        
except Exception as e:
    print(f"❌ Error creating Lambda role: {e}")
    exit(1)

# ============================================================================
# STEP 2: Create Lambda Function Code
# ============================================================================
print("Step 2: Creating Lambda function code...")

lambda_code = '''
import json
from datetime import datetime, timedelta

# Mock order data
ORDERS = {
    "ORD-001": {
        "order_id": "ORD-001",
        "product_name": "Dell XPS 15 Laptop",
        "purchase_date": (datetime.now() - timedelta(days=15)).strftime("%Y-%m-%d"),
        "amount": 1299.99,
        "category": "electronics",
        "condition": "new",
        "eligible_for_return": True,
        "days_since_purchase": 15
    },
    "ORD-002": {
        "order_id": "ORD-002",
        "product_name": "iPhone 14 Pro",
        "purchase_date": (datetime.now() - timedelta(days=45)).strftime("%Y-%m-%d"),
        "amount": 999.99,
        "category": "electronics",
        "condition": "opened",
        "eligible_for_return": False,
        "days_since_purchase": 45
    },
    "ORD-003": {
        "order_id": "ORD-003",
        "product_name": "Samsung Galaxy Tab S9",
        "purchase_date": (datetime.now() - timedelta(days=10)).strftime("%Y-%m-%d"),
        "amount": 649.99,
        "category": "electronics",
        "condition": "defective",
        "eligible_for_return": True,
        "days_since_purchase": 10
    }
}

def lambda_handler(event, context):
    """
    Lambda function to lookup order details by order ID.
    
    Expected input:
    {
        "order_id": "ORD-001"
    }
    
    Returns order details including eligibility for return.
    """
    try:
        # Parse input
        if isinstance(event, str):
            event = json.loads(event)
        
        order_id = event.get('order_id', '').upper()
        
        if not order_id:
            return {
                'statusCode': 400,
                'body': json.dumps({
                    'error': 'Missing required parameter: order_id'
                })
            }
        
        # Lookup order
        if order_id in ORDERS:
            order = ORDERS[order_id]
            return {
                'statusCode': 200,
                'body': json.dumps({
                    'success': True,
                    'order': order
                })
            }
        else:
            return {
                'statusCode': 404,
                'body': json.dumps({
                    'success': False,
                    'error': f'Order {order_id} not found',
                    'available_orders': list(ORDERS.keys())
                })
            }
            
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': str(e)
            })
        }
'''

print("✓ Lambda code created")
print()

# ============================================================================
# STEP 3: Package Lambda Code
# ============================================================================
print("Step 3: Packaging Lambda code...")

# Create ZIP file in memory
zip_buffer = io.BytesIO()
with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
    zip_file.writestr('lambda_function.py', lambda_code)

zip_buffer.seek(0)
lambda_zip = zip_buffer.read()

print(f"✓ Lambda package created ({len(lambda_zip)} bytes)")
print()

# ============================================================================
# STEP 4: Create or Update Lambda Function
# ============================================================================
print("Step 4: Creating Lambda function...")

try:
    # Check if function exists
    try:
        lambda_client.get_function(FunctionName=FUNCTION_NAME)
        print(f"⚠️  Function already exists, updating code...")
        
        # Update function code
        update_response = lambda_client.update_function_code(
            FunctionName=FUNCTION_NAME,
            ZipFile=lambda_zip
        )
        
        function_arn = update_response['FunctionArn']
        print(f"✓ Function code updated: {function_arn}")
        print()
        
    except lambda_client.exceptions.ResourceNotFoundException:
        # Create new function
        create_response = lambda_client.create_function(
            FunctionName=FUNCTION_NAME,
            Runtime='python3.12',
            Role=lambda_role_arn,
            Handler='lambda_function.lambda_handler',
            Code={'ZipFile': lambda_zip},
            Description='Lookup order details by order ID for returns processing',
            Timeout=30,
            MemorySize=128,
            Environment={
                'Variables': {
                    'REGION': REGION
                }
            }
        )
        
        function_arn = create_response['FunctionArn']
        print(f"✓ Function created: {function_arn}")
        
        # Wait for function to be active
        print("Waiting for function to be active...")
        time.sleep(5)
        print("✓ Function ready")
        print()
        
except Exception as e:
    print(f"❌ Error creating Lambda function: {e}")
    exit(1)

# ============================================================================
# STEP 5: Create Tool Schema for Gateway
# ============================================================================
print("Step 5: Creating tool schema for Gateway integration...")

tool_schema = {
    "name": "lookup_order",
    "description": "Look up order details by order ID. Returns order information including product name, purchase date, amount, and return eligibility. Use this to check order status before processing returns.",
    "inputSchema": {
        "type": "object",
        "properties": {
            "order_id": {
                "type": "string",
                "description": "The order ID to lookup (e.g., ORD-001, ORD-002, ORD-003)"
            }
        },
        "required": ["order_id"]
    }
}

print("✓ Tool schema created")
print()

# ============================================================================
# STEP 6: Save Configuration
# ============================================================================
print("Step 6: Saving configuration to lambda_config.json...")

config = {
    "function_name": FUNCTION_NAME,
    "function_arn": function_arn,
    "lambda_role_arn": lambda_role_arn,
    "region": REGION,
    "tool_schema": tool_schema,
    "sample_orders": [
        {
            "order_id": "ORD-001",
            "description": "Recent laptop (15 days old, eligible for return)"
        },
        {
            "order_id": "ORD-002",
            "description": "Old phone (45 days old, NOT eligible for return)"
        },
        {
            "order_id": "ORD-003",
            "description": "Defective tablet (10 days old, eligible for return)"
        }
    ]
}

with open('lambda_config.json', 'w') as f:
    json.dump(config, f, indent=2)

print("✓ Configuration saved to lambda_config.json")
print()

# ============================================================================
# STEP 7: Test Lambda Function
# ============================================================================
print("Step 7: Testing Lambda function...")

try:
    test_payload = {"order_id": "ORD-001"}
    test_response = lambda_client.invoke(
        FunctionName=FUNCTION_NAME,
        InvocationType='RequestResponse',
        Payload=json.dumps(test_payload)
    )
    
    response_payload = json.loads(test_response['Payload'].read())
    print(f"✓ Test invocation successful")
    print(f"  Response: {json.dumps(response_payload, indent=2)}")
    print()
    
except Exception as e:
    print(f"⚠️  Test invocation failed: {e}")
    print()

# ============================================================================
# SUMMARY
# ============================================================================
print("=" * 80)
print("LAMBDA FUNCTION SETUP COMPLETE")
print("=" * 80)
print()
print("Configuration Summary:")
print(f"  Function Name: {FUNCTION_NAME}")
print(f"  Function ARN: {function_arn}")
print(f"  Runtime: Python 3.12")
print(f"  Tool Name: lookup_order")
print()
print("Sample Orders:")
print("  • ORD-001: Dell XPS 15 Laptop (15 days old, eligible)")
print("  • ORD-002: iPhone 14 Pro (45 days old, NOT eligible)")
print("  • ORD-003: Samsung Galaxy Tab S9 (10 days old, defective, eligible)")
print()
print("✅ Lambda function is ready to be added as a Gateway target!")
print()
print("Next Steps:")
print("  1. Create a Gateway using Cognito credentials")
print("  2. Add this Lambda function as a gateway target")
print("  3. Configure your agent to use the Gateway tools")
print()
