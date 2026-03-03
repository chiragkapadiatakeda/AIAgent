"""
Test script for returns_refunds_agent
Tests various customer service scenarios
"""

import os
import sys
import importlib.util

# Set required environment variable
os.environ["KNOWLEDGE_BASE_ID"] = "B8EZWXPVKR"

# Import run_agent from 01_returns_refunds_agent.py using importlib
spec = importlib.util.spec_from_file_location("returns_agent", "01_returns_refunds_agent.py")
returns_agent = importlib.util.module_from_spec(spec)
sys.modules["returns_agent"] = returns_agent
spec.loader.exec_module(returns_agent)

# Get the run_agent function
run_agent = returns_agent.run_agent

def test_agent():
    """Run test scenarios for the returns agent"""
    
    test_cases = [
        {
            "name": "Test 1: Current Time",
            "query": "What time is it?"
        },
        {
            "name": "Test 2: Return Eligibility Check",
            "query": "Can I return a laptop I purchased 25 days ago?"
        },
        {
            "name": "Test 3: Refund Calculation",
            "query": "Calculate my refund for a $500 item returned due to defect in like-new condition"
        },
        {
            "name": "Test 4: Policy Explanation",
            "query": "Explain the return policy for electronics in a simple way"
        },
        {
            "name": "Test 5: Knowledge Base Retrieval",
            "query": "Use the retrieve tool to search the knowledge base for 'Amazon return policy for electronics'"
        }
    ]
    
    print("=" * 80)
    print("RETURNS & REFUNDS AGENT - TEST SUITE")
    print("=" * 80)
    print()
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'=' * 80}")
        print(f"{test_case['name']}")
        print(f"{'=' * 80}")
        print(f"\nQuery: {test_case['query']}")
        print(f"\n{'-' * 80}")
        print("Agent Response:")
        print(f"{'-' * 80}\n")
        
        try:
            response = run_agent(test_case['query'])
            print(response)
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            print(f"Error type: {type(e).__name__}")
        
        print(f"\n{'=' * 80}\n")
        
        # Add a small pause between tests for readability
        if i < len(test_cases):
            input("Press Enter to continue to next test...")
            print()

if __name__ == "__main__":
    print("\n🚀 Starting Returns & Refunds Agent Test Suite...\n")
    test_agent()
    print("\n✅ Test suite completed!\n")
