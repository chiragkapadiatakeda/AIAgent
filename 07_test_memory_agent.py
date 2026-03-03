"""
Test script for memory-enabled returns agent
Tests if the agent recalls customer preferences and history
"""

import os
import sys
import json
import importlib.util

# Load memory configuration
print("Loading configuration files...")
with open('memory_config.json') as f:
    memory_config = json.load(f)
    memory_id = memory_config.get('memory_id')
    print(f"✓ Memory ID: {memory_id}")

with open('kb_config.json') as f:
    kb_config = json.load(f)
    kb_id = kb_config.get('knowledge_base_id')
    print(f"✓ Knowledge Base ID: {kb_id}")

# Set environment variables (in case the agent needs them)
os.environ["MEMORY_ID"] = memory_id
os.environ["KNOWLEDGE_BASE_ID"] = kb_id

print()

# Import run_agent from 06_memory_enabled_agent.py using importlib
print("Loading memory-enabled agent...")
spec = importlib.util.spec_from_file_location("memory_agent", "06_memory_enabled_agent.py")
memory_agent = importlib.util.module_from_spec(spec)
sys.modules["memory_agent"] = memory_agent
spec.loader.exec_module(memory_agent)

# Get the run_agent function
run_agent = memory_agent.run_agent

print("✓ Agent loaded successfully")
print()

# ============================================================================
# TEST: Memory Recall
# ============================================================================
print("=" * 80)
print("MEMORY RECALL TEST")
print("=" * 80)
print()
print("Customer: user_001")
print("Session: session_003 (new session)")
print()
print("This test checks if the agent can recall:")
print("  • Customer's communication preference (email notifications)")
print("  • Past return history (defective laptop)")
print("  • Previous inquiries (return windows for electronics)")
print()
print("=" * 80)
print()

# Test query
test_query = "Hi! I'm thinking about returning something. What do you remember about my preferences?"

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
        session_id="session_003"
    )
    
    print(response)
    print()
    
    # Analyze the response
    print("=" * 80)
    print("MEMORY RECALL ANALYSIS")
    print("=" * 80)
    print()
    
    response_lower = response.lower()
    
    # Check for email preference recall
    email_mentioned = any(word in response_lower for word in ['email', 'notification', 'communicate'])
    print(f"✓ Email preference recalled: {'YES' if email_mentioned else 'NO'}")
    
    # Check for laptop return recall
    laptop_mentioned = any(word in response_lower for word in ['laptop', 'defective', 'returned', 'previous'])
    print(f"✓ Past laptop return recalled: {'YES' if laptop_mentioned else 'NO'}")
    
    # Check for personalization
    personalized = any(word in response_lower for word in ['remember', 'recall', 'noted', 'preference', 'history'])
    print(f"✓ Personalized response: {'YES' if personalized else 'NO'}")
    
    print()
    
    if email_mentioned and laptop_mentioned:
        print("🎉 SUCCESS: Agent successfully recalled customer preferences and history!")
    elif email_mentioned or laptop_mentioned:
        print("⚠️  PARTIAL: Agent recalled some information but not all details")
    else:
        print("❌ ISSUE: Agent did not recall stored preferences")
        print("   Note: Memory retrieval may need more time to process (20-30 seconds)")
    
    print()
    
except Exception as e:
    print(f"❌ Error running agent: {str(e)}")
    print(f"Error type: {type(e).__name__}")
    import traceback
    traceback.print_exc()

print()
print("=" * 80)
print("TEST COMPLETE")
print("=" * 80)
print()
