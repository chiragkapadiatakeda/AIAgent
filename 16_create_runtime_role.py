#!/usr/bin/env python3
"""
Script to create IAM execution role for AgentCore Runtime.

This script creates an IAM role with permissions for:
- Bedrock model access
- Memory operations
- Knowledge Base retrieval
- CloudWatch logging
- X-Ray tracing
- Gateway invocation
- ECR image access
"""

import json
import boto3
import time

print("=" * 80)
print("IAM EXECUTION ROLE SETUP FOR AGENTCORE RUNTIME")
print("=" * 80)
print()

# Configuration
REGION = "us-west-2"
ROLE_NAME = f"AgentCoreRuntimeExecutionRole-{int(time.time())}"
POLICY_NAME = f"AgentCoreRuntimePolicy-{int(time.time())}"

# Create IAM client
iam_client = boto3.client('iam', region_name=REGION)

# Get AWS account ID
sts_client = boto3.client('sts', region_name=REGION)
account_id = sts_client.get_caller_identity()['Account']

print(f"AWS Account: {account_id}")
print(f"Region: {REGION}")
print(f"Role Name: {ROLE_NAME}")
print()

# ============================================================================
# STEP 1: Create Trust Policy
# ============================================================================
print("Step 1: Creating trust policy for bedrock-agentcore.amazonaws.com...")

trust_policy = {
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Principal": {
                "Service": "bedrock-agentcore.amazonaws.com"
            },
            "Action": "sts:AssumeRole"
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
    role_response = iam_client.create_role(
        RoleName=ROLE_NAME,
        AssumeRolePolicyDocument=json.dumps(trust_policy),
        Description="Execution role for AgentCore Runtime with comprehensive permissions"
    )
    role_arn = role_response['Role']['Arn']
    print(f"✓ Role created: {ROLE_NAME}")
    print(f"✓ Role ARN: {role_arn}")
    print()
except Exception as e:
    print(f"❌ Error creating role: {e}")
    exit(1)

# ============================================================================
# STEP 3: Create Permissions Policy
# ============================================================================
print("Step 3: Creating comprehensive permissions policy...")

permissions_policy = {
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "BedrockModelAccess",
            "Effect": "Allow",
            "Action": [
                "bedrock:InvokeModel",
                "bedrock:InvokeModelWithResponseStream"
            ],
            "Resource": "*"
        },
        {
            "Sid": "AgentCoreMemoryAccess",
            "Effect": "Allow",
            "Action": [
                "bedrock-agentcore:GetMemory",
                "bedrock-agentcore:CreateEvent",
                "bedrock-agentcore:GetLastKTurns",
                "bedrock-agentcore:RetrieveMemory",
                "bedrock-agentcore:ListEvents",
                "bedrock-agentcore:GetMemoryRecord",
                "bedrock-agentcore:RetrieveMemoryRecords",
                "bedrock-agentcore:ListMemoryRecords"
            ],
            "Resource": f"arn:aws:bedrock-agentcore:{REGION}:{account_id}:memory/*"
        },
        {
            "Sid": "KnowledgeBaseAccess",
            "Effect": "Allow",
            "Action": [
                "bedrock-agent:Retrieve"
            ],
            "Resource": f"arn:aws:bedrock:{REGION}:{account_id}:knowledge-base/*"
        },
        {
            "Sid": "CloudWatchLogsAccess",
            "Effect": "Allow",
            "Action": [
                "logs:CreateLogGroup",
                "logs:CreateLogStream",
                "logs:PutLogEvents",
                "logs:DescribeLogStreams"
            ],
            "Resource": [
                f"arn:aws:logs:{REGION}:{account_id}:log-group:/aws/bedrock-agentcore/*",
                f"arn:aws:logs:{REGION}:{account_id}:log-group:*"
            ]
        },
        {
            "Sid": "XRayAccess",
            "Effect": "Allow",
            "Action": [
                "xray:PutTraceSegments",
                "xray:PutTelemetryRecords"
            ],
            "Resource": "*"
        },
        {
            "Sid": "GatewayAccess",
            "Effect": "Allow",
            "Action": [
                "bedrock-agentcore:InvokeGateway",
                "bedrock-agentcore:GetGateway",
                "bedrock-agentcore:ListGatewayTargets"
            ],
            "Resource": f"arn:aws:bedrock-agentcore:{REGION}:{account_id}:gateway/*"
        },
        {
            "Sid": "ECRAccess",
            "Effect": "Allow",
            "Action": [
                "ecr:GetAuthorizationToken",
                "ecr:BatchCheckLayerAvailability",
                "ecr:GetDownloadUrlForLayer",
                "ecr:BatchGetImage"
            ],
            "Resource": "*"
        },
        {
            "Sid": "WorkloadIdentityAccess",
            "Effect": "Allow",
            "Action": [
                "bedrock-agentcore:GetWorkloadAccessToken",
                "bedrock-agentcore:GetWorkloadAccessTokenForJWT",
                "bedrock-agentcore:GetWorkloadAccessTokenForUserId"
            ],
            "Resource": [
                f"arn:aws:bedrock-agentcore:{REGION}:{account_id}:workload-identity-directory/default",
                f"arn:aws:bedrock-agentcore:{REGION}:{account_id}:workload-identity-directory/default/workload-identity/*"
            ]
        },
        {
            "Sid": "CloudWatchMetrics",
            "Effect": "Allow",
            "Action": "cloudwatch:PutMetricData",
            "Resource": "*",
            "Condition": {
                "StringEquals": {
                    "cloudwatch:namespace": "bedrock-agentcore"
                }
            }
        }
    ]
}

try:
    policy_response = iam_client.create_policy(
        PolicyName=POLICY_NAME,
        PolicyDocument=json.dumps(permissions_policy),
        Description="Comprehensive permissions for AgentCore Runtime"
    )
    policy_arn = policy_response['Policy']['Arn']
    print(f"✓ Policy created: {POLICY_NAME}")
    print(f"✓ Policy ARN: {policy_arn}")
    print()
except Exception as e:
    print(f"❌ Error creating policy: {e}")
    print("Cleaning up role...")
    try:
        iam_client.delete_role(RoleName=ROLE_NAME)
    except:
        pass
    exit(1)

# ============================================================================
# STEP 4: Attach Policy to Role
# ============================================================================
print("Step 4: Attaching policy to role...")

try:
    iam_client.attach_role_policy(
        RoleName=ROLE_NAME,
        PolicyArn=policy_arn
    )
    print("✓ Policy attached to role")
    print()
except Exception as e:
    print(f"❌ Error attaching policy: {e}")
    print("Cleaning up resources...")
    try:
        iam_client.delete_policy(PolicyArn=policy_arn)
        iam_client.delete_role(RoleName=ROLE_NAME)
    except:
        pass
    exit(1)

# ============================================================================
# STEP 5: Wait for Role Propagation
# ============================================================================
print("Step 5: Waiting for role to propagate...")

try:
    waiter = iam_client.get_waiter('role_exists')
    waiter.wait(RoleName=ROLE_NAME)
    print("✓ Role propagation confirmed")
except Exception as e:
    print(f"⚠️  Waiter not available, using 10-second sleep")
    time.sleep(10)
    print("✓ Role propagation wait complete")

print()

# ============================================================================
# STEP 6: Save Configuration
# ============================================================================
print("Step 6: Saving configuration to runtime_execution_role_config.json...")

config = {
    "role_name": ROLE_NAME,
    "role_arn": role_arn,
    "policy_name": POLICY_NAME,
    "policy_arn": policy_arn,
    "region": REGION,
    "account_id": account_id
}

with open('runtime_execution_role_config.json', 'w') as f:
    json.dump(config, f, indent=2)

print("✓ Configuration saved")
print()

# ============================================================================
# SUMMARY
# ============================================================================
print("=" * 80)
print("RUNTIME EXECUTION ROLE SETUP COMPLETE")
print("=" * 80)
print()
print("Configuration Summary:")
print(f"  Role Name: {ROLE_NAME}")
print(f"  Role ARN: {role_arn}")
print(f"  Policy ARN: {policy_arn}")
print()
print("Permissions Granted:")
print("  ✓ Bedrock - InvokeModel, InvokeModelWithResponseStream")
print("  ✓ Memory - GetMemory, CreateEvent, RetrieveMemory, ListEvents")
print("  ✓ Knowledge Base - Retrieve (bedrock-agent:Retrieve)")
print("  ✓ CloudWatch Logs - CreateLogGroup, CreateLogStream, PutLogEvents")
print("  ✓ X-Ray - PutTraceSegments, PutTelemetryRecords")
print("  ✓ Gateway - InvokeGateway, GetGateway, ListGatewayTargets")
print("  ✓ ECR - GetAuthorizationToken, BatchGetImage, etc.")
print("  ✓ Workload Identity - Secure credential management")
print()
print("✅ This role is ready for AgentCore Runtime deployment!")
print()
print("Next Steps:")
print("  1. Create a runtime-ready agent with @app.entrypoint")
print("  2. Configure runtime: agentcore configure --entrypoint agent.py")
print("  3. Deploy: agentcore launch")
print()
