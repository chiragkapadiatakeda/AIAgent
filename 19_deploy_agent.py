#!/usr/bin/env python3
"""
Complete deployment script for returns_refunds_agent to AgentCore Runtime.

This script:
1. Loads all configuration files
2. Configures runtime deployment settings
3. Sets environment variables
4. Deploys to AgentCore Runtime
5. Saves agent ARN to runtime_config.json
"""

import json
import os
from bedrock_agentcore_starter_toolkit import Runtime

print("=" * 80)
print("AGENTCORE RUNTIME DEPLOYMENT")
print("=" * 80)

# ============================================================================
# STEP 1: Load all configuration files
# ============================================================================
print("\n[1/5] Loading configuration files...")

config_files = {}

# Load Memory config
try:
    with open('memory_config.json') as f:
        config_files['memory'] = json.load(f)
    print(f"  ✓ Memory ID: {config_files['memory']['memory_id']}")
except FileNotFoundError:
    print("  ✗ memory_config.json not found")
    exit(1)

# Load Gateway config
try:
    with open('gateway_config.json') as f:
        config_files['gateway'] = json.load(f)
    print(f"  ✓ Gateway URL: {config_files['gateway']['gateway_url']}")
except FileNotFoundError:
    print("  ✗ gateway_config.json not found")
    exit(1)

# Load Cognito config
try:
    with open('cognito_config.json') as f:
        config_files['cognito'] = json.load(f)
    print(f"  ✓ Cognito Client ID: {config_files['cognito']['client_id']}")
except FileNotFoundError:
    print("  ✗ cognito_config.json not found")
    exit(1)

# Load Runtime Execution Role config
try:
    with open('runtime_execution_role_config.json') as f:
        config_files['role'] = json.load(f)
    print(f"  ✓ Execution Role: {config_files['role']['role_name']}")
except FileNotFoundError:
    print("  ✗ runtime_execution_role_config.json not found")
    exit(1)

# Load Knowledge Base config
try:
    with open('kb_config.json') as f:
        config_files['kb'] = json.load(f)
    print(f"  ✓ Knowledge Base ID: {config_files['kb']['knowledge_base_id']}")
except FileNotFoundError:
    print("  ✗ kb_config.json not found")
    exit(1)

# ============================================================================
# STEP 2: Initialize Runtime and configure deployment settings
# ============================================================================
print("\n[2/5] Configuring runtime deployment settings...")

runtime = Runtime()

# Build authorizer configuration for Cognito JWT
auth_config = {
    "customJWTAuthorizer": {
        "allowedClients": [config_files['cognito']["client_id"]],
        "discoveryUrl": config_files['cognito']["discovery_url"]
    }
}

# Configure runtime deployment
runtime.configure(
    entrypoint="17_runtime_agent.py",
    agent_name="returns_refunds_agent",
    execution_role=config_files['role']["role_arn"],
    auto_create_ecr=True,
    memory_mode="NO_MEMORY",  # We handle memory in code
    requirements_file="requirements.txt",
    region="us-west-2",
    authorizer_configuration=auth_config
)

print("  ✓ Runtime configured")
print(f"    - Entrypoint: 17_runtime_agent.py")
print(f"    - Agent name: returns_refunds_agent")
print(f"    - Region: us-west-2")
print(f"    - Configuration saved to .bedrock_agentcore.yaml")

# ============================================================================
# STEP 3: Build environment variables
# ============================================================================
print("\n[3/5] Setting environment variables...")

env_vars = {
    # Memory configuration
    "MEMORY_ID": config_files['memory']["memory_id"],
    
    # Knowledge Base configuration
    "KNOWLEDGE_BASE_ID": config_files['kb']["knowledge_base_id"],
    
    # Gateway configuration
    "GATEWAY_URL": config_files['gateway']["gateway_url"],
    
    # Cognito authentication
    "COGNITO_CLIENT_ID": config_files['cognito']["client_id"],
    "COGNITO_CLIENT_SECRET": config_files['cognito']["client_secret"],
    "COGNITO_DISCOVERY_URL": config_files['cognito']["discovery_url"],
    
    # OAuth scopes
    "OAUTH_SCOPES": " ".join(config_files['cognito'].get("scopes", [
        "returns-gateway-api/read",
        "returns-gateway-api/write"
    ]))
}

print("  Environment variables set:")
for key, value in env_vars.items():
    if "SECRET" in key or "PASSWORD" in key:
        print(f"    {key}: ***")
    else:
        print(f"    {key}: {value}")

# ============================================================================
# STEP 4: Deploy to AgentCore Runtime
# ============================================================================
print("\n[4/5] Deploying to AgentCore Runtime...")
print("\n" + "-" * 80)
print("This process will:")
print("  1. Create CodeBuild project")
print("  2. Build Docker container from your agent code")
print("  3. Push container to Amazon ECR")
print("  4. Deploy to AgentCore Runtime")
print("\n⏱️  Expected time: 5-10 minutes")
print("☕ Grab a coffee while the deployment runs...")
print("-" * 80 + "\n")

try:
    launch_result = runtime.launch(
        env_vars=env_vars,
        auto_update_on_conflict=True
    )
    
    agent_arn = launch_result.agent_arn
    print(f"\n  ✓ Deployment initiated successfully!")
    print(f"    Agent ARN: {agent_arn}")
    
except Exception as e:
    print(f"\n  ✗ Deployment failed: {e}")
    exit(1)

# ============================================================================
# STEP 5: Save agent ARN to runtime_config.json
# ============================================================================
print("\n[5/5] Saving runtime configuration...")

runtime_output_config = {
    "agent_arn": agent_arn,
    "agent_name": "returns_refunds_agent",
    "region": "us-west-2",
    "memory_id": config_files['memory']["memory_id"],
    "gateway_url": config_files['gateway']["gateway_url"],
    "knowledge_base_id": config_files['kb']["knowledge_base_id"],
    "cognito_client_id": config_files['cognito']["client_id"],
    "cognito_discovery_url": config_files['cognito']["discovery_url"]
}

with open('runtime_config.json', 'w') as f:
    json.dump(runtime_output_config, f, indent=2)

print("  ✓ Configuration saved to runtime_config.json")

# ============================================================================
# DEPLOYMENT COMPLETE
# ============================================================================
print("\n" + "=" * 80)
print("DEPLOYMENT INITIATED SUCCESSFULLY!")
print("=" * 80)
print("\nNext Steps:")
print("\n1. Monitor deployment status:")
print("   python 20_check_runtime_status.py")
print("\n2. Wait for status to show 'READY' (may take 5-10 minutes)")
print("\n3. Once READY, test your agent:")
print("   python 21_invoke_runtime_agent.py")
print("\n4. View logs and monitoring:")
print("   python 22_view_runtime_logs.py")
print("\n" + "=" * 80)
