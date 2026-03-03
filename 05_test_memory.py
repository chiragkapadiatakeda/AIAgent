#!/usr/bin/env python3
"""
Script to test memory retrieval from AgentCore Memory.

This script retrieves memories for user_001 from all namespaces to show
what the agent remembers about the customer.
"""

import json

try:
    from bedrock_agentcore.memory import MemoryClient
except ImportError:
    print("✗ Error: bedrock_agentcore package not found")
    print("  Install with: pip install bedrock-agentcore")
    exit(1)

# Load memory_id from config
print("Loading memory configuration...")
with open('memory_config.json') as f:
    config = json.load(f)
    memory_id = config['memory_id']

print(f"✓ Using Memory ID: {memory_id}")
print(f"✓ Region: us-west-2")
print(f"✓ Customer ID: user_001")
print()

# Create memory client
memory_client = MemoryClient(region_name='us-west-2')

# ============================================================================
# RETRIEVE FROM PREFERENCES NAMESPACE
# ============================================================================
print("=" * 80)
print("PREFERENCES NAMESPACE: app/user_001/preferences")
print("=" * 80)
print()
print("Query: 'customer preferences and communication'")
print()

try:
    preferences_memories = memory_client.retrieve_memories(
        memory_id=memory_id,
        namespace="app/user_001/preferences",
        query="customer preferences and communication",
        top_k=3
    )
    
    if preferences_memories:
        print(f"✓ Retrieved {len(preferences_memories)} preference memories")
        print()
        
        for i, memory in enumerate(preferences_memories, 1):
            print(f"Preference Memory {i}:")
            print("─" * 80)
            content = memory.get('content', {})
            if isinstance(content, dict):
                text = content.get('text', 'N/A')
            else:
                text = str(content)
            print(f"Content: {text}")
            
            relevance = memory.get('relevanceScore', 'N/A')
            if isinstance(relevance, (int, float)):
                print(f"Relevance Score: {relevance:.3f}")
            else:
                print(f"Relevance Score: {relevance}")
            print()
    else:
        print("⚠️  No preference memories found")
        print("   Memory extraction may still be processing (takes 20-30 seconds)")
        print()
        
except Exception as e:
    print(f"❌ Error retrieving preferences: {e}")
    print()

# ============================================================================
# RETRIEVE FROM SEMANTIC NAMESPACE
# ============================================================================
print("=" * 80)
print("SEMANTIC NAMESPACE: app/user_001/semantic")
print("=" * 80)
print()
print("Query: 'return history and past interactions'")
print()

try:
    semantic_memories = memory_client.retrieve_memories(
        memory_id=memory_id,
        namespace="app/user_001/semantic",
        query="return history and past interactions",
        top_k=5
    )
    
    if semantic_memories:
        print(f"✓ Retrieved {len(semantic_memories)} semantic memories")
        print()
        
        for i, memory in enumerate(semantic_memories, 1):
            print(f"Semantic Memory {i}:")
            print("─" * 80)
            content = memory.get('content', {})
            if isinstance(content, dict):
                text = content.get('text', 'N/A')
            else:
                text = str(content)
            print(f"Content: {text}")
            
            relevance = memory.get('relevanceScore', 'N/A')
            if isinstance(relevance, (int, float)):
                print(f"Relevance Score: {relevance:.3f}")
            else:
                print(f"Relevance Score: {relevance}")
            print()
    else:
        print("⚠️  No semantic memories found")
        print("   Memory extraction may still be processing (takes 20-30 seconds)")
        print()
        
except Exception as e:
    print(f"❌ Error retrieving semantic memories: {e}")
    print()

# ============================================================================
# RETRIEVE FROM SUMMARY NAMESPACE (session_001)
# ============================================================================
print("=" * 80)
print("SUMMARY NAMESPACE: app/user_001/session_001/summary")
print("=" * 80)
print()
print("Query: 'conversation summary'")
print()

try:
    summary_memories = memory_client.retrieve_memories(
        memory_id=memory_id,
        namespace="app/user_001/session_001/summary",
        query="conversation summary",
        top_k=3
    )
    
    if summary_memories:
        print(f"✓ Retrieved {len(summary_memories)} summary memories")
        print()
        
        for i, memory in enumerate(summary_memories, 1):
            print(f"Summary Memory {i}:")
            print("─" * 80)
            content = memory.get('content', {})
            if isinstance(content, dict):
                text = content.get('text', 'N/A')
            else:
                text = str(content)
            print(f"Content: {text}")
            
            relevance = memory.get('relevanceScore', 'N/A')
            if isinstance(relevance, (int, float)):
                print(f"Relevance Score: {relevance:.3f}")
            else:
                print(f"Relevance Score: {relevance}")
            print()
    else:
        print("⚠️  No summary memories found")
        print("   Memory extraction may still be processing (takes 20-30 seconds)")
        print()
        
except Exception as e:
    print(f"❌ Error retrieving summaries: {e}")
    print()

# ============================================================================
# SUMMARY
# ============================================================================
print("=" * 80)
print("WHAT THE AGENT REMEMBERS ABOUT user_001")
print("=" * 80)
print()
print("The agent has access to:")
print("  • Customer preferences (communication methods, etc.)")
print("  • Semantic facts (past returns, product interactions)")
print("  • Conversation summaries (context from previous sessions)")
print()
print("This memory enables personalized, context-aware customer service!")
print()
