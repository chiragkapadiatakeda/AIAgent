#!/usr/bin/env python3
"""
Script to launch agent to AgentCore Runtime.

This creates a CodeBuild pipeline, builds Docker container, pushes to ECR,
and deploys to runtime. Process takes 5-10 minutes.
"""

import json
import os
from bedrock_agentcore_starter_toolkit import Runtime

# Load configuration files that exist
config_files = {}

if os.path.exists('memory_config.json'):
    with open('memory_config.json') as f:
        config_files['memory'] = json.load(f)

if os.path.exists('gateway_config.json'):
    with open('gateway_config.json') as f:
        config_files['gateway'] = json.load(f)

if os.path.exists('cognito_config.json'):
    with open('cognito_config.json') as f:
        config_files['cognito'] = json.load(f)
else:
    print("❌ Error: cognito_config.json not found")
    exit(1)

if os.path.exists('runtime_execution_role_config.json'):
    with open('runtime_execution_role_config.json') as f:
        config_files['role'] = json.load(f)
else:
    print("❌ Error: runtime_execution_role_config.json not found")
    exit(1)

# Load .bedrock_agentcore.yaml to get agent name and entrypoint
if not os.path.exists('.bedrock_agentcore.yaml'):
    print("❌ Error: .bedrock_agentcore.yaml not found")
    print("Please run configure_runtime.py first")
    exit(1)

import yaml
with open('.bedrock_agentcore.yaml') as f:
    runtime_config = yaml.safe_load(f)

default_agent = runtime_config.get('default_agent')
agent_config = runtime_config.get('agents', {}).get(default_agent, {})
agent_name = agent_config.get('name')
entrypoint = agent_config.get('entrypoint')

# Initialize Runtime
runtime = Runtime()

# Build authorizer configuration for Cognito JWT
auth_config = {
    "customJWTAuthorizer": {
        "allowedClients": [config_files['cognito']["client_id"]],
        "discoveryUrl": config_files['cognito']["discovery_url"]
    }
}

# Configure runtime (loads existing config or creates new one)
print("Configuring runtime...")
runtime.configure(
    entrypoint=entrypoint,
    agent_name=agent_name,
    execution_role=config_files['role']["role_arn"],
    auto_create_ecr=True,
    memory_mode="NO_MEMORY",
    requirements_file="requirements.txt",
    region="us-west-2",
    authorizer_configuration=auth_config
)
print("✓ Runtime configured")

# Build environment variables from config files
env_vars = {}

# Add environment variables passed from MCP tool
env_vars.update({"MEMORY_ID": "returns_refunds_memory-oX32OOH3yI", "KNOWLEDGE_BASE_ID": "B8EZWXPVKR", "GATEWAY_URL": "https://returnsrefundsgateway-ocpjdrki3t.gateway.bedrock-agentcore.us-west-2.amazonaws.com/mcp", "COGNITO_CLIENT_ID": "41ue3rba5733gcqsccdm6025qs", "COGNITO_CLIENT_SECRET": "g9de97i6jluv86chmhgsthmvi0ofm4f0dlvi82keh50bt1mihfo", "COGNITO_DISCOVERY_URL": "https://cognito-idp.us-west-2.amazonaws.com/us-west-2_QaNawlVuX/.well-known/openid-configuration"})

# Add memory ID if available
if 'memory' in config_files:
    env_vars["MEMORY_ID"] = config_files['memory']["memory_id"]

# Add gateway info if available
if 'gateway' in config_files:
    env_vars["GATEWAY_URL"] = config_files['gateway']["gateway_url"]

# Add Cognito credentials
env_vars["COGNITO_CLIENT_ID"] = config_files['cognito']["client_id"]
env_vars["COGNITO_CLIENT_SECRET"] = config_files['cognito']["client_secret"]
env_vars["COGNITO_DISCOVERY_URL"] = config_files['cognito']["discovery_url"]
env_vars["OAUTH_SCOPES"] = " ".join(config_files['cognito'].get("scopes", ["agentcore-gateway/read", "agentcore-gateway/write"]))

print("\nEnvironment variables:")
for key in env_vars:
    if "SECRET" in key or "PASSWORD" in key:
        print(f"  {key}: ***")
    else:
        print(f"  {key}: {env_vars[key]}")

# Launch agent
print("\n" + "=" * 80)
print("LAUNCHING AGENT TO AGENTCORE RUNTIME")
print("=" * 80)
print("\nThis process will:")
print("  1. Create CodeBuild project")
print("  2. Build Docker container from your agent code")
print("  3. Push container to Amazon ECR")
print("  4. Deploy to AgentCore Runtime")
print("\n⏱️  Expected time: 5-10 minutes")
print("\n☕ Grab a coffee while the deployment runs...")
print("=" * 80)

launch_result = runtime.launch(
    env_vars=env_vars,
    auto_update_on_conflict=True
)

agent_arn = launch_result.agent_arn

# Save agent ARN to config
runtime_output_config = {
    "agent_arn": agent_arn,
    "agent_name": agent_name,
    "region": "us-west-2"
}

# Add memory_id if available
if 'memory' in config_files:
    runtime_output_config["memory_id"] = config_files['memory']["memory_id"]

# Add gateway_url if available
if 'gateway' in config_files:
    runtime_output_config["gateway_url"] = config_files['gateway']["gateway_url"]

with open('runtime_config.json', 'w') as f:
    json.dump(runtime_output_config, f, indent=2)

print(f"\n✓ Agent deployment initiated!")
print(f"  Agent ARN: {agent_arn}")
print(f"✓ Configuration saved to runtime_config.json")
print("\n" + "=" * 80)
print("NEXT STEPS")
print("=" * 80)
print("\n1. Monitor deployment status:")
print("   Run: python check_runtime_status.py")
print("\n2. Wait for status to show 'READY' (may take a few more minutes)")
print("\n3. Once READY, test your agent:")
print("   Run: python invoke_agent.py")
print("\n" + "=" * 80)
