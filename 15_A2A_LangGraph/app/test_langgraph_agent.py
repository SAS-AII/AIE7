"""Test script for the A2A LangGraph Agent.

This script demonstrates how to use the A2A LangGraph agent that communicates
with the main A2A agent through the A2A protocol.
"""

import asyncio
import logging
import os
from typing import List, Dict, Any
from dotenv import load_dotenv

from app.a2a_coordinator_agent import A2ACoordinatorAgent, A2ACoordinatorInterface

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class A2ALangGraphTester:
    """Test suite for the A2A LangGraph agent."""
    
    def __init__(self):
        self.agent = A2ACoordinatorAgent()
        self.test_results = []
        
    async def initialize(self) -> bool:
        """Initialize the agent and test connection."""
        print("🔧 Initializing A2A LangGraph Agent...")
        success = await self.agent.initialize()
        
        if success:
            print("✅ A2A LangGraph Agent initialized successfully!")
            
            # Get agent info
            agent_info = self.agent.get_agent_info()
            if agent_info:
                print(f"📋 Agent Information:")
                print(f"   Name: {agent_info['name']}")
                print(f"   Description: {agent_info['description']}")
                print(f"   Skills: {', '.join(agent_info['skills'])}")
                print(f"   Capabilities: {agent_info['capabilities']}")
            
            return True
        else:
            print("❌ Failed to initialize A2A LangGraph Agent")
            return False
    
    async def test_basic_queries(self):
        """Test basic query processing through the coordinator."""
        print("\n🧪 Testing Basic Query Processing...")
        
        test_queries = [
            "Hello, how are you?",
            "What is 2+2?",
            "Can you help me with a simple question?",
            "Tell me a joke"
        ]
        
        for query in test_queries:
            print(f"\n🔍 Testing: {query}")
            result = self.agent.process_query(query)
            
            # Extract response
            response = "No response"
            if result.get("messages"):
                last_message = result["messages"][-1]
                if hasattr(last_message, 'content'):
                    response = last_message.content
            
            print(f"📝 Response: {response}")
            print(f"🤖 Needs A2A Agent: {result.get('needs_a2a_agent', False)}")
            
            self.test_results.append({
                "test": "basic_query",
                "query": query,
                "response": response,
                "needs_a2a_agent": result.get('needs_a2a_agent', False),
                "success": True
            })
    
    async def test_a2a_agent_queries(self):
        """Test queries that should trigger A2A agent usage."""
        print("\n🧪 Testing A2A Agent Queries...")
        
        a2a_queries = [
            "What are the latest developments in AI?",
            "Find recent papers about transformer architectures",
            "What do the policy documents say about student loans?",
            "Search for information about quantum computing",
            "Find academic papers on large language models"
        ]
        
        for query in a2a_queries:
            print(f"\n🔍 Testing A2A Query: {query}")
            
            # First, test coordinator analysis
            result = self.agent.process_query(query)
            print(f"📊 Coordinator Analysis: {result.get('coordinator_analysis', 'None')}")
            print(f"🤖 Needs A2A Agent: {result.get('needs_a2a_agent', False)}")
            
            # If coordinator decides to use A2A agent, test direct query
            if result.get('needs_a2a_agent', False):
                print("🔄 Testing direct A2A agent query...")
                try:
                    a2a_response = await self.agent.query_a2a_agent_directly(query)
                    print(f"📝 A2A Agent Response: {a2a_response[:200]}...")
                    
                    self.test_results.append({
                        "test": "a2a_agent_query",
                        "query": query,
                        "coordinator_analysis": result.get('coordinator_analysis'),
                        "a2a_response": a2a_response,
                        "success": True
                    })
                except Exception as e:
                    print(f"❌ Error querying A2A agent: {e}")
                    self.test_results.append({
                        "test": "a2a_agent_query",
                        "query": query,
                        "error": str(e),
                        "success": False
                    })
            else:
                print("⚠️  Coordinator decided not to use A2A agent")
                self.test_results.append({
                    "test": "a2a_agent_query",
                    "query": query,
                    "coordinator_analysis": result.get('coordinator_analysis'),
                    "success": False,
                    "reason": "Coordinator did not route to A2A agent"
                })
    
    async def test_multi_turn_conversation(self):
        """Test multi-turn conversation capabilities."""
        print("\n🧪 Testing Multi-turn Conversation...")
        
        conversation = [
            "What are the latest developments in AI?",
            "Can you find more specific information about large language models?",
            "What papers have been published recently on this topic?"
        ]
        
        for i, query in enumerate(conversation):
            print(f"\n🔍 Turn {i+1}: {query}")
            
            # Process through coordinator
            result = self.agent.process_query(query)
            
            # Extract response
            response = "No response"
            if result.get("messages"):
                last_message = result["messages"][-1]
                if hasattr(last_message, 'content'):
                    response = last_message.content
            
            print(f"📝 Coordinator Response: {response}")
            
            # If A2A agent is needed, test direct query
            if result.get('needs_a2a_agent', False):
                print("🔄 Executing A2A agent query...")
                try:
                    a2a_response = await self.agent.query_a2a_agent_directly(query)
                    print(f"📝 A2A Agent Response: {a2a_response[:200]}...")
                except Exception as e:
                    print(f"❌ Error: {e}")
            
            self.test_results.append({
                "test": "multi_turn",
                "turn": i+1,
                "query": query,
                "coordinator_response": response,
                "needs_a2a_agent": result.get('needs_a2a_agent', False),
                "success": True
            })
    
    def print_test_summary(self):
        """Print a summary of all test results."""
        print("\n📊 Test Results Summary")
        print("=" * 50)
        
        total_tests = len(self.test_results)
        successful_tests = sum(1 for result in self.test_results if result.get('success', False))
        
        print(f"Total Tests: {total_tests}")
        print(f"Successful: {successful_tests}")
        print(f"Failed: {total_tests - successful_tests}")
        print(f"Success Rate: {(successful_tests/total_tests)*100:.1f}%")
        
        # Group by test type
        test_types = {}
        for result in self.test_results:
            test_type = result.get('test', 'unknown')
            if test_type not in test_types:
                test_types[test_type] = []
            test_types[test_type].append(result)
        
        print("\n📋 Test Type Breakdown:")
        for test_type, results in test_types.items():
            success_count = sum(1 for r in results if r.get('success', False))
            print(f"  {test_type}: {success_count}/{len(results)} successful")
    
    async def run_all_tests(self):
        """Run all test suites."""
        print("🚀 Starting A2A LangGraph Agent Test Suite")
        print("=" * 60)
        
        # Initialize
        if not await self.initialize():
            return False
        
        # Run test suites
        await self.test_basic_queries()
        await self.test_a2a_agent_queries()
        await self.test_multi_turn_conversation()
        
        # Print summary
        self.print_test_summary()
        
        return True


async def run_interactive_demo():
    """Run an interactive demo of the A2A coordinator agent."""
    print("🎮 Starting Interactive Demo")
    print("=" * 40)
    
    interface = A2ACoordinatorInterface()
    await interface.start_interactive_session()


def print_usage_guide():
    """Print a comprehensive usage guide."""
    print("📖 A2A LangGraph Agent Usage Guide")
    print("=" * 60)
    
    print("""
🤖 What is the A2A LangGraph Agent?

The A2A LangGraph Agent is a sophisticated coordinator that can communicate with 
your main A2A agent through the A2A protocol. It acts as an intelligent router 
that decides when to use the main A2A agent's capabilities.

🛠️ Key Features:

1. **Intelligent Routing**: Analyzes user requests and decides when to use the A2A agent
2. **A2A Protocol Integration**: Communicates with the main agent using A2A protocol
3. **Multi-turn Conversations**: Maintains context across conversation turns
4. **Error Handling**: Robust error handling and connection management
5. **Async Support**: Full async/await support for better performance

🔧 How to Use:

1. **Basic Usage**:
   ```python
   from app.a2a_langgraph_agent import A2ALangGraphAgent
   
   # Initialize agent
   agent = A2ALangGraphAgent()
   await agent.initialize()
   
   # Process a query
   result = agent.process_query("What are the latest AI developments?")
   ```

2. **Direct A2A Agent Queries**:
   ```python
   # Bypass coordinator and query A2A agent directly
   response = await agent.query_a2a_agent_directly("Find papers on transformers")
   ```

3. **Interactive Session**:
   ```python
   from app.a2a_langgraph_agent import InteractiveA2AClient
   
   client = InteractiveA2AClient()
   await client.start_interactive_session()
   ```

🧪 Testing:

1. **Run All Tests**:
   ```bash
   uv run python app/test_langgraph_agent.py
   ```

2. **Interactive Demo**:
   ```bash
   uv run python app/test_langgraph_agent.py interactive
   ```

3. **Direct Test**:
   ```bash
   uv run python app/a2a_langgraph_agent.py interactive
   ```

📋 Example Queries:

**Queries that will use A2A agent:**
- "What are the latest developments in AI?"
- "Find recent papers about transformers"
- "Search for information about quantum computing"
- "What do the policy documents say about requirements?"

**Queries that coordinator can handle directly:**
- "Hello, how are you?"
- "What is 2+2?"
- "Tell me a joke"
- "Can you help me with a simple question?"

🔍 Understanding the Flow:

1. User sends query to coordinator
2. Coordinator analyzes the request
3. If A2A agent is needed:
   - Coordinator routes to A2A agent
   - A2A agent processes with tools (web search, papers, RAG)
   - Response is returned through coordinator
4. If not needed:
   - Coordinator responds directly
5. Multi-turn context is maintained

⚙️ Configuration:

The agent uses the same environment variables as the main A2A agent:
- OPENAI_API_KEY
- TAVILY_API_KEY
- TOOL_LLM_NAME
- TOOL_LLM_URL

The A2A agent should be running on http://localhost:10000 by default.
""")


async def main():
    """Main function to run tests or interactive demo."""
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "interactive":
            await run_interactive_demo()
        elif sys.argv[1] == "guide":
            print_usage_guide()
        else:
            print("Usage: python test_langgraph_agent.py [interactive|guide]")
    else:
        # Run test suite
        tester = A2ALangGraphTester()
        await tester.run_all_tests()


if __name__ == "__main__":
    asyncio.run(main())
