"""
AgentCore Runtime Agent: returns_agent_runtime
Production-ready agent with BedrockAgentCoreApp entrypoint

Integrations:
- Memory: Enabled
- Gateway: Enabled
- Knowledge Base: Enabled
- Custom Tools: check_return_eligibility, calculate_refund_amount, format_policy_response
"""

import os
import json
from bedrock_agentcore.runtime import BedrockAgentCoreApp
from strands import Agent, tool
from strands.models import BedrockModel
from strands_tools import retrieve, current_time
from strands.tools.mcp import MCPClient
from mcp.client.streamable_http import streamablehttp_client
import requests
from bedrock_agentcore.memory.integrations.strands.config import AgentCoreMemoryConfig, RetrievalConfig
from bedrock_agentcore.memory.integrations.strands.session_manager import AgentCoreMemorySessionManager
from datetime import datetime

# Constants
MODEL_ID = "us.anthropic.claude-sonnet-4-5-20250929-v1:0"
REGION = "us-west-2"

# Initialize AgentCore Runtime app
app = BedrockAgentCoreApp()

# ============================================================================
# LOAD CONFIGURATIONS (at module level for visibility)
# ============================================================================

def load_configs():
    """Load all configuration files"""
    configs = {}
    
    # Load KB config
    try:
        with open('kb_config.json') as f:
            configs['kb'] = json.load(f)
    except FileNotFoundError:
        configs['kb'] = {'knowledge_base_id': os.environ.get('KNOWLEDGE_BASE_ID', 'YOUR_KB_ID_HERE')}
    
    # Load Memory config
    try:
        with open('memory_config.json') as f:
            configs['memory'] = json.load(f)
    except FileNotFoundError:
        configs['memory'] = {'memory_id': os.environ.get('MEMORY_ID')}
    
    # Load Gateway config
    try:
        with open('gateway_config.json') as f:
            configs['gateway'] = json.load(f)
    except FileNotFoundError:
        configs['gateway'] = {'gateway_url': os.environ.get('GATEWAY_URL')}
    
    # Load Cognito config
    try:
        with open('cognito_config.json') as f:
            configs['cognito'] = json.load(f)
    except FileNotFoundError:
        configs['cognito'] = {
            'client_id': os.environ.get('COGNITO_CLIENT_ID'),
            'client_secret': os.environ.get('COGNITO_CLIENT_SECRET'),
            'discovery_url': os.environ.get('COGNITO_DISCOVERY_URL'),
            'resource_server_identifier': 'returns-gateway-api'
        }
    
    return configs

# Load configs at module level
CONFIGS = load_configs()
KB_ID = CONFIGS['kb'].get('knowledge_base_id')

print(f"✓ Configurations loaded")
print(f"  KB ID: {KB_ID}")
print(f"  Memory ID: {CONFIGS['memory'].get('memory_id')}")
print(f"  Gateway URL: {CONFIGS['gateway'].get('gateway_url')}")

# ============================================================================
# CUSTOM TOOLS
# ============================================================================

@tool
def check_return_eligibility(purchase_date: str, category: str) -> dict:
    """
    Check if an item is eligible for return based on purchase date and category.
    
    Args:
        purchase_date: Purchase date in YYYY-MM-DD format
        category: Product category (e.g., 'electronics', 'clothing', 'books')
    
    Returns:
        Dictionary with eligibility status and reason
    """
    try:
        purchase_dt = datetime.strptime(purchase_date, '%Y-%m-%d')
        days_since_purchase = (datetime.now() - purchase_dt).days
        
        return_windows = {
            'electronics': 30,
            'clothing': 30,
            'books': 30,
            'jewelry': 30,
            'grocery': 30,
            'default': 30
        }
        
        window = return_windows.get(category.lower(), return_windows['default'])
        
        if days_since_purchase < 0:
            return {
                'eligible': False,
                'reason': 'Purchase date is in the future',
                'days_remaining': 0
            }
        elif days_since_purchase <= window:
            return {
                'eligible': True,
                'reason': f'Within {window}-day return window',
                'days_remaining': window - days_since_purchase
            }
        else:
            return {
                'eligible': False,
                'reason': f'Exceeded {window}-day return window',
                'days_remaining': 0
            }
    except ValueError:
        return {
            'eligible': False,
            'reason': 'Invalid date format. Use YYYY-MM-DD',
            'days_remaining': 0
        }

@tool
def calculate_refund_amount(original_price: float, condition: str, return_reason: str) -> dict:
    """
    Calculate refund amount based on price, condition, and return reason.
    
    Args:
        original_price: Original purchase price
        condition: Item condition ('new', 'opened', 'used', 'damaged')
        return_reason: Reason for return ('defective', 'wrong_item', 'changed_mind', 'other')
    
    Returns:
        Dictionary with refund amount and details
    """
    if original_price < 0:
        return {
            'refund_amount': 0.0,
            'refund_percentage': 0,
            'reason': 'Invalid price'
        }
    
    condition_multipliers = {
        'new': 1.0,
        'opened': 0.9,
        'used': 0.7,
        'damaged': 0.5
    }
    
    reason_adjustments = {
        'defective': 1.0,
        'wrong_item': 1.0,
        'changed_mind': 0.85,
        'other': 0.9
    }
    
    condition_mult = condition_multipliers.get(condition.lower(), 0.7)
    reason_adj = reason_adjustments.get(return_reason.lower(), 0.9)
    
    if return_reason.lower() in ['defective', 'wrong_item']:
        refund_amount = original_price
        refund_percentage = 100
    else:
        refund_amount = original_price * condition_mult * reason_adj
        refund_percentage = int(condition_mult * reason_adj * 100)
    
    return {
        'refund_amount': round(refund_amount, 2),
        'refund_percentage': refund_percentage,
        'original_price': original_price,
        'condition_applied': condition.lower(),
        'reason_applied': return_reason.lower()
    }

@tool
def format_policy_response(policy_text: str, query_context: str = '') -> str:
    """
    Format policy information in a customer-friendly way.
    
    Args:
        policy_text: Raw policy text to format
        query_context: Optional context about what the customer asked
    
    Returns:
        Formatted, customer-friendly policy text
    """
    if not policy_text or not policy_text.strip():
        return 'No policy information available.'
    
    formatted = '📋 Return Policy Information\n'
    formatted += '=' * 50 + '\n\n'
    
    if query_context:
        formatted += f'Regarding: {query_context}\n\n'
    
    lines = policy_text.strip().split('\n')
    cleaned_lines = []
    
    for line in lines:
        line = line.strip()
        if line:
            if line.startswith('-') or line.startswith('•'):
                cleaned_lines.append(f'  • {line.lstrip("-•").strip()}')
            else:
                cleaned_lines.append(line)
    
    formatted += '\n'.join(cleaned_lines)
    formatted += '\n\n' + '=' * 50
    formatted += '\n\n💡 Tip: If you have questions, I\'m here to help clarify!'
    
    return formatted

# ============================================================================
# GATEWAY HELPER FUNCTIONS
# ============================================================================

def get_cognito_token_with_scope(client_id, client_secret, discovery_url, scope):
    """Get Cognito bearer token with a specific OAuth scope"""
    try:
        discovery_response = requests.get(discovery_url, timeout=10)
        token_endpoint = discovery_response.json()['token_endpoint']
        
        response = requests.post(
            token_endpoint,
            data={
                'grant_type': 'client_credentials',
                'client_id': client_id,
                'client_secret': client_secret,
                'scope': scope
            },
            headers={'Content-Type': 'application/x-www-form-urlencoded'},
            timeout=10
        )
        
        response.raise_for_status()
        return response.json()["access_token"]
    except Exception as e:
        print(f"Error getting Cognito token: {e}")
        raise

def create_mcp_client():
    """Create MCP client for gateway access"""
    gateway_url = CONFIGS['gateway'].get('gateway_url')
    cognito_client_id = CONFIGS['cognito'].get('client_id')
    cognito_client_secret = CONFIGS['cognito'].get('client_secret')
    cognito_discovery_url = CONFIGS['cognito'].get('discovery_url')
    
    resource_server = CONFIGS['cognito'].get('resource_server_identifier', 'returns-gateway-api')
    oauth_scopes = f"{resource_server}/read {resource_server}/write"
    
    if not all([gateway_url, cognito_client_id, cognito_client_secret, cognito_discovery_url]):
        print("Warning: Gateway configuration incomplete")
        return None
    
    try:
        token = get_cognito_token_with_scope(
            cognito_client_id,
            cognito_client_secret,
            cognito_discovery_url,
            oauth_scopes
        )
        return MCPClient(
            lambda: streamablehttp_client(
                gateway_url,
                headers={"Authorization": f"Bearer {token}"},
            )
        )
    except Exception as e:
        print(f"Warning: Failed to create MCP client: {e}")
        return None

# System prompt
system_prompt = f"""Production returns assistant with full memory and gateway capabilities. Use the retrieve tool to access Amazon return policy documents for accurate information.

When using the retrieve tool, always pass these parameters:
- knowledgeBaseId: {KB_ID}
- region: {REGION}
- text: the search query

You have access to:
- Gateway tools for external operations (like lookup_order)
- Customer conversation history and preferences through memory
- Knowledge base for return policy information
- Custom tools for eligibility checks and refund calculations"""

# ============================================================================
# RUNTIME ENTRYPOINT
# ============================================================================

@app.entrypoint
def invoke(payload, context=None):
    """AgentCore Runtime entrypoint with comprehensive error handling"""
    try:
        print(f"Invocation started - Session: {context.session_id if context else 'unknown'}")
        
        # Initialize model
        bedrock_model = BedrockModel(model_id=MODEL_ID, temperature=0.3)
        
        # Get memory configuration
        memory_id = CONFIGS['memory'].get('memory_id')
        if not memory_id:
            return {"error": "MEMORY_ID not configured"}
        
        session_id = context.session_id if context else "default-session"
        actor_id = payload.get("actor_id", "default-actor")
        
        # Configure memory
        agentcore_memory_config = AgentCoreMemoryConfig(
            memory_id=memory_id,
            session_id=session_id,
            actor_id=actor_id,
            retrieval_config={
                f"app/{actor_id}/semantic": RetrievalConfig(top_k=3),
                f"app/{actor_id}/preferences": RetrievalConfig(top_k=3),
                f"app/{actor_id}/{session_id}/summary": RetrievalConfig(top_k=2),
            }
        )
        
        session_manager = AgentCoreMemorySessionManager(
            agentcore_memory_config=agentcore_memory_config,
            region_name=REGION
        )
        
        # Build tools list with custom tools
        custom_tools = [
            retrieve, 
            current_time, 
            check_return_eligibility, 
            calculate_refund_amount, 
            format_policy_response
        ]
        
        # Try to add gateway tools
        mcp_client = create_mcp_client()
        
        if mcp_client:
            try:
                with mcp_client:
                    gateway_tools = list(mcp_client.list_tools_sync())
                    print(f"✓ Loaded {len(gateway_tools)} gateway tool(s)")
                    
                    agent = Agent(
                        model=bedrock_model,
                        tools=custom_tools + gateway_tools,
                        system_prompt=system_prompt,
                        session_manager=session_manager
                    )
                    
                    user_input = payload.get("prompt", "")
                    response = agent(user_input)
                    return {"result": response.message["content"][0]["text"]}
            except Exception as e:
                print(f"Warning: Gateway tools failed, falling back: {e}")
        
        # Fallback: agent without gateway tools
        agent = Agent(
            model=bedrock_model,
            tools=custom_tools,
            system_prompt=system_prompt,
            session_manager=session_manager
        )
        
        user_input = payload.get("prompt", "")
        response = agent(user_input)
        return {"result": response.message["content"][0]["text"]}
    
    except Exception as e:
        error_msg = f"Agent invocation failed: {str(e)}"
        print(error_msg)
        import traceback
        traceback.print_exc()
        return {"error": error_msg}

if __name__ == "__main__":
    app.run()
