#!/usr/bin/env python3
"""
Script to seed AgentCore Memory with sample customer conversations.

This script adds sample conversations to demonstrate memory capabilities:
- Conversation 1: Customer mentions email preference and previous laptop return
- Conversation 2: Customer asks about return windows for electronics
"""

import json
import time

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
# CONVERSATION 1: Customer preferences and previous return
# ============================================================================
print("=" * 80)
print("CONVERSATION 1: Customer Preferences & Previous Return")
print("=" * 80)

conversation_1_messages = [
    [
        "I prefer to receive notifications via email. Also, I previously returned a defective laptop last month and the process was smooth.",
        "USER"
    ],
    [
        "Thank you for sharing that! I've noted your preference for email notifications. I'm glad to hear your previous laptop return went smoothly. Is there anything I can help you with today regarding returns or refunds?",
        "ASSISTANT"
    ]
]

print(f"\nStoring {len(conversation_1_messages)} messages...")
print(f"Session ID: session_001")
print()

memory_client.create_event(
    memory_id=memory_id,
    actor_id="user_001",
    session_id="session_001",
    messages=conversation_1_messages
)

print("✓ Conversation 1 stored successfully!")
print()

# ============================================================================
# CONVERSATION 2: Return window inquiry
# ============================================================================
print("=" * 80)
print("CONVERSATION 2: Return Window Inquiry")
print("=" * 80)

conversation_2_messages = [
    [
        "What's the return window for electronics? I'm thinking about buying a new tablet.",
        "USER"
    ],
    [
        "Great question! For most electronics on Amazon, the standard return window is 30 days from delivery. However, Amazon Digital Devices like Echo, Alexa, Fire TV Stick, and Kindle have a 7-day replacement-only policy. For tablets, you typically have 30 days to return if there are any issues. Would you like me to check the specific policy for the tablet you're considering?",
        "ASSISTANT"
    ],
    [
        "That's helpful, thank you! I'll keep that in mind.",
        "USER"
    ],
    [
        "You're welcome! Feel free to reach out if you have any questions after your purchase. Happy shopping!",
        "ASSISTANT"
    ]
]

print(f"\nStoring {len(conversation_2_messages)} messages...")
print(f"Session ID: session_002")
print()

memory_client.create_event(
    memory_id=memory_id,
    actor_id="user_001",
    session_id="session_002",
    messages=conversation_2_messages
)

print("✓ Conversation 2 stored successfully!")
print()

# ============================================================================
# WAIT FOR MEMORY PROCESSING
# ============================================================================
print("=" * 80)
print("MEMORY PROCESSING")
print("=" * 80)
print()
print("⏳ Memory strategies process data asynchronously (20-30 seconds)")
print("   - Preferences extracted → USER_PREFERENCE namespace")
print("   - Facts embedded → SEMANTIC namespace")
print("   - Summaries generated → SUMMARY namespace")
print()
print("Waiting 30 seconds for memory processing...")

for i in range(30, 0, -5):
    print(f"   {i} seconds remaining...")
    time.sleep(5)

print()
print("✓ Memory processing complete!")
print()

# ============================================================================
# SUMMARY
# ============================================================================
print("=" * 80)
print("SUMMARY")
print("=" * 80)
print()
print("✓ Successfully seeded memory with 2 conversations")
print(f"✓ Total messages stored: {len(conversation_1_messages) + len(conversation_2_messages)}")
print()
print("Memory now contains:")
print("  • Customer preference: Email notifications")
print("  • Previous interaction: Returned defective laptop")
print("  • Recent inquiry: Return windows for electronics")
print()
print("You can now test memory retrieval with the returns agent!")
print()
