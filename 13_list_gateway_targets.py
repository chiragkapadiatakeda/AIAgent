#!/usr/bin/env python3
"""
Script to list AgentCore Gateway targets.

Prerequisites:
- gateway_config.json (from gateway creation)
"""

import json
import boto3

print("=" * 80)
print("LIST GATEWAY TARGETS")
print("=" * 80)
print()

# Load configuration
print("Loading gateway configuration...")
with open('gateway_config.json') as f:
    gateway_config = json.load(f)
    print(f"✓ Gateway config loaded")
    print(f"  Gateway Name: {gateway_config['name']}")
    print(f"  Gateway ID: {gateway_config['gateway_id']}")
    print(f"  Gateway URL: {gateway_config['gateway_url']}")

print()

# Initialize AgentCore control plane client
gateway_client = boto3.client("bedrock-agentcore-control", region_name='us-west-2')

# List targets
print("Fetching gateway targets...")
print()

try:
    response = gateway_client.list_gateway_targets(
        gatewayIdentifier=gateway_config["gateway_id"]
    )
    
    targets = response.get("items", [])
    
    if not targets:
        print("⚠️  No targets found for this gateway")
        print()
    else:
        print("=" * 80)
        print(f"GATEWAY TARGETS ({len(targets)} found)")
        print("=" * 80)
        print()
        
        for i, target in enumerate(targets, 1):
            print(f"Target {i}:")
            print("─" * 80)
            print(f"  Name: {target.get('name', 'N/A')}")
            print(f"  Target ID: {target.get('targetId', 'N/A')}")
            print(f"  Status: {target.get('status', 'unknown')}")
            print(f"  Description: {target.get('description', 'N/A')}")
            
            # Show creation/update times if available
            if 'createdAt' in target:
                print(f"  Created: {target['createdAt']}")
            if 'updatedAt' in target:
                print(f"  Updated: {target['updatedAt']}")
            
            print()
        
        print("=" * 80)
        print("SUMMARY")
        print("=" * 80)
        print()
        print(f"Total Targets: {len(targets)}")
        
        # Count by status
        status_counts = {}
        for target in targets:
            status = target.get('status', 'unknown')
            status_counts[status] = status_counts.get(status, 0) + 1
        
        print("Status Breakdown:")
        for status, count in status_counts.items():
            print(f"  • {status}: {count}")
        
        print()
        
except Exception as e:
    print(f"❌ Error listing targets: {e}")
    exit(1)

print("✅ Gateway targets listed successfully!")
print()
