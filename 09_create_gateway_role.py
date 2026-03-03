#!/usr/bin/env python3
"""
Script to create IAM role for AgentCore Gateway.

This script creates:
- IAM role with trust policy for AgentCore Gateway service
- IAM policy with Lambda invocation permissions
- Attaches the policy to the role
"""

import boto3
import json
import time

# Configuration
REGION = 'us-west-2'
ROLE_NAME = 'AgentCoreGatewayExecutionRole'
POLICY_NAME = 'AgentCoreGatewayExecutionPolicy'

print("=" * 80)
print("IAM ROLE SETUP FOR AGENTCORE GATEWAY")
print("=" * 80)
print()
print(f"Region: {REGION}")
print(f"Role Name: {ROLE_NAME}")
print(f"Policy Name: {POLICY_NAME}")
print()

# Create IAM client
iam_client = boto3.client('iam')
sts_client = boto3.client('sts', region_name=REGION)

# Get account ID
account_id = sts_client.get_caller_identity()['Account']
print(f"AWS Account ID: {account_id}")
print()

# ============================================================================
# STEP 1: Create Trust Policy (AssumeRole Policy)
# ============================================================================
print("Step 1: Creating trust policy for AgentCore Gateway...")

trust_policy = {
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Principal": {
                "Service": "bedrock-agentcore.amazonaws.com"
            },
            "Action": "sts:AssumeRole",
            "Condition": {
                "StringEquals": {
                    "aws:SourceAccount": account_id
                }
            }
        }
    ]
}

print("✓ Trust policy created")
print()

# ============================================================================
# STEP 2: Create IAM Role
# ============================================================================
print("Step 2: Creating IAM role...")

try:
    # Check if role already exists
    try:
        existing_role = iam_client.get_role(RoleName=ROLE_NAME)
        role_arn = existing_role['Role']['Arn']
        print(f"⚠️  Role already exists: {role_arn}")
        print("   Using existing role")
        print()
    except iam_client.exceptions.NoSuchEntityException:
        # Create new role
        role_response = iam_client.create_role(
            RoleName=ROLE_NAME,
            AssumeRolePolicyDocument=json.dumps(trust_policy),
            Description='Execution role for AgentCore Gateway to invoke Lambda functions',
            MaxSessionDuration=3600
        )
        
        role_arn = role_response['Role']['Arn']
        print(f"✓ Role created: {role_arn}")
        print()
        
        # Wait for role to propagate
        print("Waiting for role to propagate...")
        time.sleep(10)
        print("✓ Role ready")
        print()
        
except Exception as e:
    print(f"❌ Error creating role: {e}")
    exit(1)

# ============================================================================
# STEP 3: Create IAM Policy for Lambda Invocation
# ============================================================================
print("Step 3: Creating IAM policy for Lambda invocation...")

policy_document = {
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "lambda:InvokeFunction",
                "lambda:InvokeAsync"
            ],
            "Resource": f"arn:aws:lambda:{REGION}:{account_id}:function:*"
        },
        {
            "Effect": "Allow",
            "Action": [
                "logs:CreateLogGroup",
                "logs:CreateLogStream",
                "logs:PutLogEvents"
            ],
            "Resource": f"arn:aws:logs:{REGION}:{account_id}:log-group:/aws/bedrock-agentcore/gateway/*"
        }
    ]
}

try:
    # Check if policy already exists
    policy_arn = f"arn:aws:iam::{account_id}:policy/{POLICY_NAME}"
    
    try:
        iam_client.get_policy(PolicyArn=policy_arn)
        print(f"⚠️  Policy already exists: {policy_arn}")
        print("   Using existing policy")
        print()
    except iam_client.exceptions.NoSuchEntityException:
        # Create new policy
        policy_response = iam_client.create_policy(
            PolicyName=POLICY_NAME,
            PolicyDocument=json.dumps(policy_document),
            Description='Allows AgentCore Gateway to invoke Lambda functions and write logs'
        )
        
        policy_arn = policy_response['Policy']['Arn']
        print(f"✓ Policy created: {policy_arn}")
        print()
        
except Exception as e:
    print(f"❌ Error creating policy: {e}")
    exit(1)

# ============================================================================
# STEP 4: Attach Policy to Role
# ============================================================================
print("Step 4: Attaching policy to role...")

try:
    # Check if policy is already attached
    attached_policies = iam_client.list_attached_role_policies(RoleName=ROLE_NAME)
    policy_attached = any(p['PolicyArn'] == policy_arn for p in attached_policies['AttachedPolicies'])
    
    if policy_attached:
        print("⚠️  Policy already attached to role")
        print()
    else:
        iam_client.attach_role_policy(
            RoleName=ROLE_NAME,
            PolicyArn=policy_arn
        )
        
        print(f"✓ Policy attached to role")
        print()
        
except Exception as e:
    print(f"❌ Error attaching policy: {e}")
    exit(1)

# ============================================================================
# STEP 5: Save Configuration
# ============================================================================
print("Step 5: Saving configuration to gateway_role_config.json...")

config = {
    "role_arn": role_arn,
    "role_name": ROLE_NAME,
    "policy_arn": policy_arn,
    "policy_name": POLICY_NAME,
    "region": REGION,
    "account_id": account_id
}

with open('gateway_role_config.json', 'w') as f:
    json.dump(config, f, indent=2)

print("✓ Configuration saved to gateway_role_config.json")
print()

# ============================================================================
# SUMMARY
# ============================================================================
print("=" * 80)
print("IAM ROLE SETUP COMPLETE")
print("=" * 80)
print()
print("Configuration Summary:")
print(f"  Role ARN: {role_arn}")
print(f"  Role Name: {ROLE_NAME}")
print(f"  Policy ARN: {policy_arn}")
print(f"  Policy Name: {POLICY_NAME}")
print()
print("Permissions Granted:")
print("  ✓ Lambda function invocation")
print("  ✓ CloudWatch Logs (for gateway logging)")
print()
print("✅ Your gateway can now use this role to invoke Lambda functions!")
print()
print("Next Steps:")
print("  1. Create a Lambda function for your gateway target")
print("  2. Create a Gateway using this role ARN")
print("  3. Add the Lambda function as a gateway target")
print()
