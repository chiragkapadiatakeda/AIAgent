#!/usr/bin/env python3
"""
Script to add Lambda target to AgentCore Gateway.

Prerequisites:
- gateway_config.json (from gateway creation)
- lambda_config.json (from Lambda creation)
"""

import json
import boto3

print("=" * 80)
print("ADD LAMBDA TARGET TO GATEWAY")
print("=" * 80)
print()

# Load configurations
print("Loading configuration files...")
with open('gateway_config.json') as f:
    gateway_config = json.load(f)
    print(f"✓ Gateway config loaded")
    print(f"  Gateway ID: {gateway_config['gateway_id']}")
    print(f"  Gateway URL: {gateway_config['gateway_url']}")

with open('lambda_config.json') as f:
    lambda_config = json.load(f)
    print(f"✓ Lambda config loaded")
    print(f"  Function ARN: {lambda_config['function_arn']}")
    print(f"  Tool Name: {lambda_config['tool_schema']['name']}")

print()

# Initialize AgentCore control plane client
gateway_client = boto3.client("bedrock-agentcore-control", region_name='us-west-2')

# Extract Lambda ARN and tool schema
lambda_arn = lambda_config['function_arn']
tool_schema = [lambda_config['tool_schema']]

# Build Lambda target configuration with MCP protocol
lambda_target_config = {
    "mcp": {
        "lambda": {
            "lambdaArn": lambda_arn,
            "toolSchema": {
                "inlinePayload": tool_schema
            }
        }
    }
}

# Use gateway's IAM role for Lambda invocation
credential_config = [{"credentialProviderType": "GATEWAY_IAM_ROLE"}]

# Create target
print("Adding Lambda target to gateway...")
print(f"  Target Name: OrderLookup")
print(f"  Lambda Function: {lambda_config['function_name']}")
print(f"  Tool: {lambda_config['tool_schema']['name']}")
print()

try:
    create_response = gateway_client.create_gateway_target(
        gatewayIdentifier=gateway_config["gateway_id"],
        name="OrderLookup",
        description="Lambda function to lookup order details by order ID for returns processing",
        targetConfiguration=lambda_target_config,
        credentialProviderConfigurations=credential_config
    )
    
    target_id = create_response["targetId"]
    
    print(f"✓ Lambda target added successfully!")
    print(f"  Target ID: {target_id}")
    print(f"  Target Name: OrderLookup")
    print()
    
except Exception as e:
    print(f"❌ Error adding Lambda target: {e}")
    exit(1)

# Update gateway config with target info
print("Updating gateway configuration...")
gateway_config['target_id'] = target_id
gateway_config['target_name'] = 'OrderLookup'
gateway_config['lambda_arn'] = lambda_arn
gateway_config['tool_name'] = lambda_config['tool_schema']['name']

with open('gateway_config.json', 'w') as f:
    json.dump(gateway_config, f, indent=2)

print(f"✓ Configuration updated in gateway_config.json")
print()

# Summary
print("=" * 80)
print("LAMBDA TARGET SETUP COMPLETE")
print("=" * 80)
print()
print("Configuration Summary:")
print(f"  Gateway: {gateway_config['name']}")
print(f"  Gateway ID: {gateway_config['gateway_id']}")
print(f"  Target Name: OrderLookup")
print(f"  Target ID: {target_id}")
print(f"  Lambda Function: {lambda_config['function_name']}")
print(f"  Tool Name: {lambda_config['tool_schema']['name']}")
print()
print("Available Tool:")
print(f"  • lookup_order - {lambda_config['tool_schema']['description']}")
print()
print("✅ Your gateway now exposes the lookup_order tool!")
print()
print("Next Steps:")
print("  1. Test the gateway by calling the lookup_order tool")
print("  2. Configure your agent to use the gateway tools")
print("  3. Test the agent with order lookup queries")
print()
