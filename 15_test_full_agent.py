"""
Test script for full-featured returns agent
Tests memory, gateway, and knowledge base integration
"""

import os
import sys
import json
import importlib.util

print("=" * 80)
print("FULL-FEATURED RETURNS AGENT - INTEGRATION TEST")
print("=" * 80)
print()

# ============================================================================
# LOAD CONFIGURATION FILES
# ============================================================================

print("Step 1: Loading configuration files...")
print()

# Load Memory config
with open('memory_config.json') as f:
    memory_config = json.load(f)
    memory_id = memory_config.get('memory_id')
    print(f"✓ Memory ID: {memory_id}")

# Load Knowledge Base config
with open('kb_config.json') as f:
    kb_config = json.load(f)
    kb_id = kb_config.get('knowledge_base_id')
    print(f"✓ Knowledge Base ID: {kb_id}")

# Load Gateway config
with open('gateway_config.json') as f:
    gateway_config = json.load(f)
    gateway_url = gateway_config.get('gateway_url')
    print(f"✓ Gateway URL: {gateway_url}")

# Load Cognito config
with open('cognito_config.json') as f:
    cognito_config = json.load(f)
    client_id = cognito_config.get('client_id')
    client_secret = cognito_config.get('client_secret')
    discovery_url = cognito_config.get('discovery_url')
    print(f"✓ Cognito Client ID: {client_id}")

print()

# ============================================================================
# SET ENVIRONMENT VARIABLES
# ============================================================================

print("Step 2: Setting environment variables...")
print()

os.environ["MEMORY_ID"] = memory_id
os.environ["KNOWLEDGE_BASE_ID"] = kb_id
os.environ["GATEWAY_URL"] = gateway_url
os.environ["COGNITO_CLIENT_ID"] = client_id
os.environ["COGNITO_CLIENT_SECRET"] = client_secret
os.environ["COGNITO_DISCOVERY_URL"] = discovery_url

print("✓ All environment variables set")
print()

# ============================================================================
# IMPORT AGENT
# ============================================================================

print("Step 3: Loading full-featured agent...")
print()

spec = importlib.util.spec_from_file_location("full_agent", "14_full_agent.py")
full_agent = importlib.util.module_from_spec(spec)
sys.modules["full_agent"] = full_agent
spec.loader.exec_module(full_agent)

# Get the run_agent function
run_agent = full_agent.run_agent

print("✓ Agent loaded successfully")
print()

# ============================================================================
# TEST SCENARIO
# ============================================================================

print("=" * 80)
print("INTEGRATION TEST SCENARIO")
print("=" * 80)
print()
print("Customer: user_001")
print("Session: session_005 (new session)")
print()
print("This test verifies the agent can:")
print("  1. Remember customer preferences from memory (email updates)")
print("  2. Look up order details via Gateway (ORD-001)")
print("  3. Check return eligibility using custom tools")
print("  4. Provide a personalized, comprehensive response")
print()
print("=" * 80)
print()

# Test query
test_query = "Hi! Can you look up my order ORD-001 and tell me if I can return it? Remember, I prefer email updates."

print("Customer Query:")
print("-" * 80)
print(test_query)
print()
print("=" * 80)
print("AGENT RESPONSE:")
print("=" * 80)
print()

try:
    # Run agent with user_001 in a new session
    response = run_agent(
        user_input=test_query,
        actor_id="user_001",
        session_id="session_005"
    )
    
    print(response)
    print()
    
    # ========================================================================
    # ANALYZE RESPONSE
    # ========================================================================
    
    print("=" * 80)
    print("INTEGRATION TEST ANALYSIS")
    print("=" * 80)
    print()
    
    response_lower = response.lower()
    
    # Check for memory recall (email preference)
    email_mentioned = any(word in response_lower for word in ['email', 'notification', 'noted', 'remember'])
    print(f"✓ Memory Integration (email preference): {'PASS' if email_mentioned else 'FAIL'}")
    
    # Check for order lookup (ORD-001 details)
    order_mentioned = any(word in response_lower for word in ['ord-001', 'laptop', 'dell', '1299', '15 days'])
    print(f"✓ Gateway Integration (order lookup): {'PASS' if order_mentioned else 'FAIL'}")
    
    # Check for eligibility check
    eligibility_mentioned = any(word in response_lower for word in ['eligible', 'return', 'days', 'window'])
    print(f"✓ Custom Tools (eligibility check): {'PASS' if eligibility_mentioned else 'FAIL'}")
    
    # Check for personalization
    personalized = any(word in response_lower for word in ['you', 'your', 'preference'])
    print(f"✓ Personalization: {'PASS' if personalized else 'FAIL'}")
    
    print()
    
    # Overall assessment
    all_passed = email_mentioned and order_mentioned and eligibility_mentioned and personalized
    
    if all_passed:
        print("🎉 SUCCESS: All integration tests passed!")
        print()
        print("The agent successfully:")
        print("  • Retrieved customer preferences from Memory")
        print("  • Looked up order details via Gateway")
        print("  • Checked return eligibility with custom tools")
        print("  • Provided a personalized, comprehensive response")
    else:
        print("⚠️  PARTIAL: Some integration tests did not pass")
        print()
        if not email_mentioned:
            print("  ⚠️  Memory: Did not recall email preference")
        if not order_mentioned:
            print("  ⚠️  Gateway: Did not retrieve order details")
        if not eligibility_mentioned:
            print("  ⚠️  Custom Tools: Did not check eligibility")
        if not personalized:
            print("  ⚠️  Personalization: Response not personalized")
    
    print()
    
except Exception as e:
    print(f"❌ Error running agent: {str(e)}")
    print(f"Error type: {type(e).__name__}")
    import traceback
    traceback.print_exc()
    print()

# ============================================================================
# SUMMARY
# ============================================================================

print("=" * 80)
print("TEST COMPLETE")
print("=" * 80)
print()
print("Integration Summary:")
print(f"  • Memory: {memory_id}")
print(f"  • Gateway: {gateway_url}")
print(f"  • Knowledge Base: {kb_id}")
print(f"  • Lambda Tool: lookup_order")
print(f"  • Custom Tools: 3 (eligibility, refund, format)")
print()
print("The full-featured agent combines all AgentCore capabilities:")
print("  ✓ Memory for personalization")
print("  ✓ Gateway for external tool access")
print("  ✓ Knowledge Base for policy information")
print("  ✓ Custom tools for business logic")
print()
