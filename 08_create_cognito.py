#!/usr/bin/env python3
"""
Script to create Cognito User Pool for Gateway authentication.

This script sets up:
- Cognito User Pool (secure login system)
- User Pool Domain (for OAuth endpoints)
- App Client with client credentials flow (machine-to-machine auth)
- Resource Server with read/write scopes
"""

import boto3
import json
import time
import secrets
import string

# Configuration
REGION = 'us-west-2'
USER_POOL_NAME = 'returns-gateway-pool'
DOMAIN_PREFIX = f'returns-gateway-{secrets.token_hex(4)}'  # Unique domain prefix
RESOURCE_SERVER_IDENTIFIER = 'returns-gateway-api'
APP_CLIENT_NAME = 'returns-gateway-client'

print("=" * 80)
print("COGNITO USER POOL SETUP FOR GATEWAY")
print("=" * 80)
print()
print(f"Region: {REGION}")
print(f"User Pool Name: {USER_POOL_NAME}")
print(f"Domain Prefix: {DOMAIN_PREFIX}")
print()

# Create Cognito client
cognito_client = boto3.client('cognito-idp', region_name=REGION)

# ============================================================================
# STEP 1: Create User Pool
# ============================================================================
print("Step 1: Creating Cognito User Pool...")

try:
    user_pool_response = cognito_client.create_user_pool(
        PoolName=USER_POOL_NAME,
        Policies={
            'PasswordPolicy': {
                'MinimumLength': 8,
                'RequireUppercase': False,
                'RequireLowercase': False,
                'RequireNumbers': False,
                'RequireSymbols': False
            }
        },
        AutoVerifiedAttributes=['email'],
        Schema=[
            {
                'Name': 'email',
                'AttributeDataType': 'String',
                'Required': True,
                'Mutable': True
            }
        ]
    )
    
    user_pool_id = user_pool_response['UserPool']['Id']
    print(f"✓ User Pool created: {user_pool_id}")
    print()
    
except Exception as e:
    print(f"❌ Error creating user pool: {e}")
    exit(1)

# ============================================================================
# STEP 2: Create User Pool Domain
# ============================================================================
print("Step 2: Creating User Pool Domain...")

try:
    domain_response = cognito_client.create_user_pool_domain(
        Domain=DOMAIN_PREFIX,
        UserPoolId=user_pool_id
    )
    
    print(f"✓ Domain created: {DOMAIN_PREFIX}.auth.{REGION}.amazoncognito.com")
    print()
    
except Exception as e:
    print(f"❌ Error creating domain: {e}")
    # Cleanup user pool if domain creation fails
    cognito_client.delete_user_pool(UserPoolId=user_pool_id)
    exit(1)

# Wait for domain to be ready
print("Waiting for domain to be ready...")
time.sleep(5)
print("✓ Domain ready")
print()

# ============================================================================
# STEP 3: Create Resource Server with Scopes
# ============================================================================
print("Step 3: Creating Resource Server with read/write scopes...")

try:
    resource_server_response = cognito_client.create_resource_server(
        UserPoolId=user_pool_id,
        Identifier=RESOURCE_SERVER_IDENTIFIER,
        Name='Returns Gateway API',
        Scopes=[
            {
                'ScopeName': 'read',
                'ScopeDescription': 'Read access to gateway tools'
            },
            {
                'ScopeName': 'write',
                'ScopeDescription': 'Write access to gateway tools'
            }
        ]
    )
    
    print(f"✓ Resource Server created: {RESOURCE_SERVER_IDENTIFIER}")
    print("✓ Scopes: read, write")
    print()
    
except Exception as e:
    print(f"❌ Error creating resource server: {e}")
    # Cleanup
    cognito_client.delete_user_pool_domain(Domain=DOMAIN_PREFIX, UserPoolId=user_pool_id)
    cognito_client.delete_user_pool(UserPoolId=user_pool_id)
    exit(1)

# ============================================================================
# STEP 4: Create App Client for Machine-to-Machine Auth
# ============================================================================
print("Step 4: Creating App Client with client credentials flow...")

try:
    app_client_response = cognito_client.create_user_pool_client(
        UserPoolId=user_pool_id,
        ClientName=APP_CLIENT_NAME,
        GenerateSecret=True,  # Required for client credentials flow
        AllowedOAuthFlows=['client_credentials'],
        AllowedOAuthFlowsUserPoolClient=True,
        AllowedOAuthScopes=[
            f'{RESOURCE_SERVER_IDENTIFIER}/read',
            f'{RESOURCE_SERVER_IDENTIFIER}/write'
        ],
        ExplicitAuthFlows=[],  # No user auth flows needed
        PreventUserExistenceErrors='ENABLED'
    )
    
    client_id = app_client_response['UserPoolClient']['ClientId']
    print(f"✓ App Client created: {client_id}")
    print()
    
except Exception as e:
    print(f"❌ Error creating app client: {e}")
    # Cleanup
    cognito_client.delete_user_pool_domain(Domain=DOMAIN_PREFIX, UserPoolId=user_pool_id)
    cognito_client.delete_user_pool(UserPoolId=user_pool_id)
    exit(1)

# ============================================================================
# STEP 5: Get Client Secret
# ============================================================================
print("Step 5: Retrieving client secret...")

try:
    client_details = cognito_client.describe_user_pool_client(
        UserPoolId=user_pool_id,
        ClientId=client_id
    )
    
    client_secret = client_details['UserPoolClient']['ClientSecret']
    print("✓ Client secret retrieved")
    print()
    
except Exception as e:
    print(f"❌ Error retrieving client secret: {e}")
    exit(1)

# ============================================================================
# STEP 6: Build Configuration URLs
# ============================================================================
print("Step 6: Building OAuth endpoints...")

# CRITICAL: Use IDP-based discovery URL (not hosted UI domain)
discovery_url = f"https://cognito-idp.{REGION}.amazonaws.com/{user_pool_id}/.well-known/openid-configuration"
token_endpoint = f"https://cognito-idp.{REGION}.amazonaws.com/{user_pool_id}/oauth2/token"

print(f"✓ Discovery URL: {discovery_url}")
print(f"✓ Token Endpoint: {token_endpoint}")
print()

# ============================================================================
# STEP 7: Save Configuration
# ============================================================================
print("Step 7: Saving configuration to cognito_config.json...")

config = {
    "user_pool_id": user_pool_id,
    "domain_prefix": DOMAIN_PREFIX,
    "client_id": client_id,
    "client_secret": client_secret,
    "token_endpoint": token_endpoint,
    "discovery_url": discovery_url,
    "region": REGION,
    "resource_server_identifier": RESOURCE_SERVER_IDENTIFIER,
    "scopes": [
        f"{RESOURCE_SERVER_IDENTIFIER}/read",
        f"{RESOURCE_SERVER_IDENTIFIER}/write"
    ]
}

with open('cognito_config.json', 'w') as f:
    json.dump(config, f, indent=2)

print("✓ Configuration saved to cognito_config.json")
print()

# ============================================================================
# SUMMARY
# ============================================================================
print("=" * 80)
print("COGNITO SETUP COMPLETE")
print("=" * 80)
print()
print("Configuration Summary:")
print(f"  User Pool ID: {user_pool_id}")
print(f"  Domain Prefix: {DOMAIN_PREFIX}")
print(f"  Client ID: {client_id}")
print(f"  Client Secret: {client_secret[:10]}...{client_secret[-10:]}")
print(f"  Token Endpoint: {token_endpoint}")
print(f"  Discovery URL: {discovery_url}")
print()
print("OAuth Scopes:")
print(f"  - {RESOURCE_SERVER_IDENTIFIER}/read")
print(f"  - {RESOURCE_SERVER_IDENTIFIER}/write")
print()
print("✅ Your gateway can now use these credentials for authentication!")
print()
print("Next Steps:")
print("  1. Create a Gateway using these Cognito credentials")
print("  2. Add Lambda or API targets to the Gateway")
print("  3. Configure your agent to use the Gateway tools")
print()
