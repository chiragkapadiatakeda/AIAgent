#!/usr/bin/env python3
"""
Script to check AgentCore Runtime deployment status.
Monitors until READY or FAILED.
"""

import json
import os
import time
from bedrock_agentcore_starter_toolkit import Runtime

print("=" * 80)
print("AGENTCORE RUNTIME STATUS CHECK")
print("=" * 80)

# Check if runtime config exists
if not os.path.exists('runtime_config.json'):
    print("\n❌ Error: Agent not deployed yet")
    print("Please run 19_deploy_agent.py first")
    exit(1)

# Load configuration files
with open('runtime_execution_role_config.json') as f:
    role_config = json.load(f)
with open('cognito_config.json') as f:
    cognito_config = json.load(f)
with open('runtime_config.json') as f:
    deployed_config = json.load(f)

# Load .bedrock_agentcore.yaml to get agent name and entrypoint
if not os.path.exists('.bedrock_agentcore.yaml'):
    print("\n❌ Error: .bedrock_agentcore.yaml not found")
    print("Please run 19_deploy_agent.py first")
    exit(1)

import yaml
with open('.bedrock_agentcore.yaml') as f:
    runtime_config = yaml.safe_load(f)

default_agent = runtime_config.get('default_agent')
agent_config = runtime_config.get('agents', {}).get(default_agent, {})
agent_name = agent_config.get('name')
entrypoint = agent_config.get('entrypoint')

print(f"\nAgent: {agent_name}")
print(f"ARN: {deployed_config['agent_arn']}")
print(f"Region: us-west-2")

# Initialize Runtime
runtime = Runtime()

# Build authorizer configuration for Cognito JWT
auth_config = {
    "customJWTAuthorizer": {
        "allowedClients": [cognito_config["client_id"]],
        "discoveryUrl": cognito_config["discovery_url"]
    }
}

# Configure runtime (to load existing configuration)
print("\nLoading runtime configuration...")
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

# Monitor status
print("\n" + "=" * 80)
print("MONITORING DEPLOYMENT STATUS")
print("=" * 80)

max_attempts = 30  # Monitor for up to 5 minutes (30 * 10 seconds)
attempt = 0

while attempt < max_attempts:
    try:
        status_response = runtime.status()
        status = status_response.endpoint["status"]
        
        timestamp = time.strftime("%H:%M:%S")
        print(f"\n[{timestamp}] Status: {status}")
        
        if status == "READY":
            print("\n" + "=" * 80)
            print("✅ AGENT IS READY!")
            print("=" * 80)
            print("\nEndpoint Details:")
            print(json.dumps(status_response.endpoint, indent=2, default=str))
            print("\n" + "=" * 80)
            print("NEXT STEPS")
            print("=" * 80)
            print("\n1. Test your agent:")
            print("   python3 21_invoke_runtime_agent.py")
            print("\n2. View logs:")
            print("   python3 22_view_runtime_logs.py")
            print("\n3. Access GenAI Observability Dashboard:")
            print("   https://console.aws.amazon.com/cloudwatch/home?region=us-west-2#gen-ai-observability/agent-core")
            print("\n" + "=" * 80)
            break
            
        elif status in ["CREATE_FAILED", "UPDATE_FAILED"]:
            print("\n" + "=" * 80)
            print("❌ DEPLOYMENT FAILED!")
            print("=" * 80)
            print("\nEndpoint Details:")
            print(json.dumps(status_response.endpoint, indent=2, default=str))
            print("\nCheck CloudWatch logs for details:")
            print(f"  Log group: /aws/bedrock-agentcore/runtimes/{deployed_config['agent_arn'].split('/')[-1]}-DEFAULT")
            print("\nOr run:")
            print("  python3 22_view_runtime_logs.py")
            exit(1)
            
        elif status in ["CREATING", "UPDATING"]:
            print("  ⏳ Deployment in progress... (checking again in 10 seconds)")
            attempt += 1
            if attempt < max_attempts:
                time.sleep(10)
            
        else:
            print(f"  ⚠️  Unknown status: {status}")
            print("\nEndpoint Details:")
            print(json.dumps(status_response.endpoint, indent=2, default=str))
            break
            
    except Exception as e:
        print(f"\n❌ Error checking status: {e}")
        exit(1)

if attempt >= max_attempts:
    print("\n" + "=" * 80)
    print("⏱️  MONITORING TIMEOUT")
    print("=" * 80)
    print("\nDeployment is taking longer than expected.")
    print("Run this script again to continue monitoring:")
    print("  python3 20_check_status.py")
