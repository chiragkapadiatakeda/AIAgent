#!/usr/bin/env python3
"""
Script to create AgentCore Gateway.

Prerequisites:
- cognito_config.json (from Cognito setup)
- gateway_role_config.json (from IAM role setup)
"""

import json
import boto3

print("=" * 80)
print("AGENTCORE GATEWAY SETUP")
print("=" * 80)
print()

# Load configuration
print("Loading configuration files...")
with open('cognito_config.json') as f:
    cognito_config = json.load(f)
    print(f"✓ Cognito config loaded")
    print(f"  Client ID: {cognito_config['client_id']}")
    print(f"  Discovery URL: {cognito_config['discovery_url']}")

with open('gateway_role_config.json') as f:
    role_config = json.load(f)
    print(f"✓ Gateway role config loaded")
    print(f"  Role ARN: {role_config['role_arn']}")

print()

# Initialize AgentCore control plane client
gateway_client = boto3.client("bedrock-agentcore-control", region_name='us-west-2')

# Build auth configuration for Cognito JWT
auth_config = {
    "customJWTAuthorizer": {
        "allowedClients": [cognito_config["client_id"]],
        "discoveryUrl": cognito_config["discovery_url"]
    }
}

# Create gateway
print("Creating AgentCore Gateway...")
print(f"  Name: ReturnsRefundsGateway")
print(f"  Protocol: MCP")
print(f"  Authorizer: CUSTOM_JWT (Cognito)")
print()

try:
    create_response = gateway_client.create_gateway(
        name="ReturnsRefundsGateway",
        roleArn=role_config["role_arn"],
        protocolType="MCP",
        authorizerType="CUSTOM_JWT",
        authorizerConfiguration=auth_config,
        description="Gateway for returns and refunds agent to access order lookup tools"
    )
    
    # Extract gateway details
    gateway_id = create_response["gatewayId"]
    gateway_url = create_response["gatewayUrl"]
    gateway_arn = create_response["gatewayArn"]
    
    print(f"✓ Gateway created successfully!")
    print(f"  Gateway ID: {gateway_id}")
    print(f"  Gateway URL: {gateway_url}")
    print(f"  Gateway ARN: {gateway_arn}")
    print()
    
except Exception as e:
    print(f"❌ Error creating gateway: {e}")
    exit(1)

# Save gateway config
print("Saving configuration to gateway_config.json...")

config = {
    "id": gateway_id,
    "gateway_id": gateway_id,
    "gateway_url": gateway_url,
    "gateway_arn": gateway_arn,
    "name": "ReturnsRefundsGateway",
    "region": "us-west-2",
    "role_arn": role_config["role_arn"],
    "client_id": cognito_config["client_id"],
    "discovery_url": cognito_config["discovery_url"]
}

with open('gateway_config.json', 'w') as f:
    json.dump(config, f, indent=2)

print(f"✓ Configuration saved to gateway_config.json")
print()

# Summary
print("=" * 80)
print("GATEWAY SETUP COMPLETE")
print("=" * 80)
print()
print("Configuration Summary:")
print(f"  Gateway Name: ReturnsRefundsGateway")
print(f"  Gateway ID: {gateway_id}")
print(f"  Gateway URL: {gateway_url}")
print(f"  Protocol: MCP")
print(f"  Authentication: OAuth2 via Cognito")
print()
print("✅ Your gateway is ready to accept targets!")
print()
print("Next Steps:")
print("  1. Add Lambda function as a gateway target")
print("  2. Test the gateway with a sample request")
print("  3. Configure your agent to use the gateway tools")
print()
