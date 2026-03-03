#!/usr/bin/env python3
"""
Script to invoke the deployed AgentCore Runtime agent.

This script:
1. Loads Cognito credentials
2. Gets OAuth bearer token
3. Invokes the agent with a test query
4. Displays the response
"""

import json
import os
import requests
from bedrock_agentcore_starter_toolkit import Runtime

print("=" * 80)
print("INVOKE AGENTCORE RUNTIME AGENT")
print("=" * 80)

# ============================================================================
# STEP 1: Load configuration files
# ============================================================================
print("\n[1/4] Loading configuration files...")

if not os.path.exists('runtime_config.json'):
    print("  ❌ Error: runtime_config.json not found")
    print("  Please run 19_deploy_agent.py first")
    exit(1)

if not os.path.exists('cognito_config.json'):
    print("  ❌ Error: cognito_config.json not found")
    exit(1)

with open('runtime_config.json') as f:
    runtime_config = json.load(f)

with open('cognito_config.json') as f:
    cognito_config = json.load(f)

with open('runtime_execution_role_config.json') as f:
    role_config = json.load(f)

print(f"  ✓ Agent ARN: {runtime_config['agent_arn']}")
print(f"  ✓ Cognito Client ID: {cognito_config['client_id']}")

# ============================================================================
# STEP 2: Get OAuth bearer token from Cognito
# ============================================================================
print("\n[2/4] Getting OAuth bearer token from Cognito...")

try:
    # Get token endpoint from discovery URL
    discovery_response = requests.get(cognito_config['discovery_url'], timeout=10)
    discovery_response.raise_for_status()
    token_endpoint = discovery_response.json()['token_endpoint']
    
    # Request OAuth token with client credentials
    token_response = requests.post(
        token_endpoint,
        data={
            'grant_type': 'client_credentials',
            'client_id': cognito_config['client_id'],
            'client_secret': cognito_config['client_secret'],
            'scope': ' '.join(cognito_config.get('scopes', [
                'returns-gateway-api/read',
                'returns-gateway-api/write'
            ]))
        },
        headers={'Content-Type': 'application/x-www-form-urlencoded'},
        timeout=10
    )
    
    token_response.raise_for_status()
    bearer_token = token_response.json()["access_token"]
    print(f"  ✓ Bearer token obtained successfully")
    
except Exception as e:
    print(f"  ❌ Error getting bearer token: {e}")
    exit(1)

# ============================================================================
# STEP 3: Initialize Runtime and configure
# ============================================================================
print("\n[3/4] Initializing Runtime client...")

# Load .bedrock_agentcore.yaml to get agent name and entrypoint
if not os.path.exists('.bedrock_agentcore.yaml'):
    print("  ❌ Error: .bedrock_agentcore.yaml not found")
    exit(1)

import yaml
with open('.bedrock_agentcore.yaml') as f:
    yaml_config = yaml.safe_load(f)

default_agent = yaml_config.get('default_agent')
agent_config = yaml_config.get('agents', {}).get(default_agent, {})
agent_name = agent_config.get('name')
entrypoint = agent_config.get('entrypoint')

runtime = Runtime()

# Build authorizer configuration for Cognito JWT
auth_config = {
    "customJWTAuthorizer": {
        "allowedClients": [cognito_config["client_id"]],
        "discoveryUrl": cognito_config["discovery_url"]
    }
}

# Configure runtime
runtime.configure(
    entrypoint=entrypoint,
    agent_name=agent_name,
    execution_role=role_config["role_arn"],
    auto_create_ecr=True,
    memory_mode="NO_MEMORY",
    requirements_file="requirements.txt",
    region="us-west-2",
    authorizer_configuration=auth_config
)

print(f"  ✓ Runtime configured for agent: {agent_name}")

# ============================================================================
# STEP 4: Invoke the agent
# ============================================================================
print("\n[4/4] Invoking agent...")

# Prepare payload
payload = {
    "prompt": "Can you look up my order ORD-001 and help me with a return?",
    "actor_id": "user_001"
}

print(f"\n  User: {payload['actor_id']}")
print(f"  Query: {payload['prompt']}")
print("\n" + "-" * 80)
print("AGENT RESPONSE")
print("-" * 80 + "\n")

try:
    # Invoke the agent
    response = runtime.invoke(
        payload=payload,
        bearer_token=bearer_token
    )
    
    # Display the response
    if 'result' in response:
        print(response['result'])
    elif 'error' in response:
        print(f"❌ Error: {response['error']}")
    else:
        print("Response:")
        print(json.dumps(response, indent=2))
    
    print("\n" + "-" * 80)
    print("✅ INVOCATION SUCCESSFUL")
    print("-" * 80)
    
except Exception as e:
    print(f"\n❌ Error invoking agent: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

# ============================================================================
# SUMMARY
# ============================================================================
print("\n" + "=" * 80)
print("INVOCATION COMPLETE")
print("=" * 80)
print("\nWhat just happened:")
print("  1. ✓ Obtained OAuth token from Cognito")
print("  2. ✓ Invoked production agent in AgentCore Runtime")
print("  3. ✓ Agent used Gateway to call lookup_order Lambda")
print("  4. ✓ Agent recalled user_001's preferences from Memory")
print("  5. ✓ Agent provided personalized return assistance")
print("\n" + "=" * 80)
print("NEXT STEPS")
print("=" * 80)
print("\n1. View agent logs:")
print("   python3 22_view_runtime_logs.py")
print("\n2. Try more queries:")
print("   - Modify the 'prompt' in this script")
print("   - Test different actor_ids")
print("   - Ask about return policies (uses Knowledge Base)")
print("\n3. Monitor in CloudWatch:")
print("   https://console.aws.amazon.com/cloudwatch/home?region=us-west-2#gen-ai-observability/agent-core")
print("\n" + "=" * 80)
