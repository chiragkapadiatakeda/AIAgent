#!/usr/bin/env python3
"""
Script to configure AgentCore Runtime deployment.
"""

import json
from bedrock_agentcore_starter_toolkit import Runtime

# Load configuration
with open('runtime_execution_role_config.json') as f:
    role_config = json.load(f)
with open('cognito_config.json') as f:
    cognito_config = json.load(f)

# Initialize Runtime
runtime = Runtime()

# Build authorizer configuration for Cognito JWT
auth_config = {
    "customJWTAuthorizer": {
        "allowedClients": [cognito_config["client_id"]],
        "discoveryUrl": cognito_config["discovery_url"]
    }
}

# Configure runtime deployment
print("Configuring AgentCore Runtime...")
response = runtime.configure(
    entrypoint="17_runtime_agent.py",
    agent_name="returns_agent_runtime",
    execution_role=role_config["role_arn"],
    auto_create_ecr=True,
    memory_mode="NO_MEMORY",
    requirements_file="requirements.txt",
    region="us-west-2",
    authorizer_configuration=auth_config
)

print("✓ Runtime configured successfully!")
print("  Configuration saved to .bedrock_agentcore.yaml")
print("  Next step: Run launch script to deploy the agent")
