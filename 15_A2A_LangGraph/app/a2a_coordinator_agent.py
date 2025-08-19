"""A2A Coordinator Agent - LangGraph Agent for A2A Protocol Communication

This agent demonstrates how to build a LangGraph graph that can "use" the main A2A agent
through the A2A protocol. It acts as an intelligent coordinator that analyzes user requests
and decides when to leverage the capabilities of the main A2A agent.
"""

import asyncio
import logging
import os
from typing import Dict, Any, Annotated, TypedDict, List, Optional
from uuid import uuid4

import httpx
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field
from dotenv import load_dotenv

from a2a.client import A2ACardResolver, A2AClient
from a2a.types import (
    MessageSendParams,
    SendMessageRequest,
)

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class A2ACoordinatorState(TypedDict):
    """State schema for the A2A coordinator agent."""
    messages: Annotated[List, add_messages]
    a2a_responses: List[str]
    current_task_id: Optional[str]
    current_context_id: Optional[str]
    coordinator_analysis: Optional[str]
    needs_a2a_agent: bool
    a2a_query: Optional[str]


class A2AQueryResponse(BaseModel):
    """Response model from A2A agent."""
    response: str = Field(description="The response from the A2A agent")
    task_id: Optional[str] = Field(default=None, description="Task ID for follow-up messages")
    context_id: Optional[str] = Field(default=None, description="Context ID for follow-up messages")
    status: str = Field(description="Status of the response (completed, working, error)")


class A2AClientManager:
    """Manages A2A client connections and provides async query capabilities."""
    
    def __init__(self, base_url: str = "http://localhost:10000"):
        self.base_url = base_url
        self.client = None
        self.agent_card = None
        self.current_task_id = None
        self.current_context_id = None
        self._initialized = False
        self._httpx_client = None
        
    async def initialize(self):
        """Initialize the A2A client connection."""
        if self._initialized:
            return True
            
        try:
            # Create a persistent httpx client (do not use context manager)
            self._httpx_client = httpx.AsyncClient(timeout=httpx.Timeout(60.0))

            resolver = A2ACardResolver(
                httpx_client=self._httpx_client,
                base_url=self.base_url,
            )

            self.agent_card = await resolver.get_agent_card()
            self.client = A2AClient(
                httpx_client=self._httpx_client, 
                agent_card=self.agent_card
            )
            self._initialized = True
            logger.info(f"✅ Connected to A2A agent: {self.agent_card.name}")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to connect to A2A agent: {e}")
            return False

    async def close(self):
        """Close the HTTP client and reset state."""
        try:
            if self._httpx_client is not None:
                await self._httpx_client.aclose()
        finally:
            self._httpx_client = None
            self._initialized = False
    
    async def query_a2a_agent(self, query: str) -> A2AQueryResponse:
        """Send a query to the A2A agent and get response."""
        if not self._initialized:
            success = await self.initialize()
            if not success:
                return A2AQueryResponse(
                    response="Failed to connect to A2A agent",
                    status="error"
                )
        
        try:
            # Reset task and context IDs for each new query to avoid session conflicts
            self.current_task_id = None
            self.current_context_id = None
            
            send_message_payload = {
                'message': {
                    'role': 'user',
                    'parts': [{'kind': 'text', 'text': query}],
                    'message_id': uuid4().hex,
                },
            }
            
            request = SendMessageRequest(
                id=str(uuid4()), 
                params=MessageSendParams(**send_message_payload)
            )
            
            response = await self.client.send_message(request)
            
            # Debug: Log the response structure
            logger.info(f"Response type: {type(response)}")
            logger.info(f"Response root: {getattr(response, 'root', 'No root')}")
            if hasattr(response, 'root'):
                logger.info(f"Response root result: {getattr(response.root, 'result', 'No result')}")
                if hasattr(response.root, 'result'):
                    logger.info(f"Response artifacts: {getattr(response.root.result, 'artifacts', 'No artifacts')}")
                    if getattr(response.root.result, 'artifacts', None):
                        for i, artifact in enumerate(response.root.result.artifacts):
                            logger.info(f"Artifact {i}: {artifact}")
                            if hasattr(artifact, 'parts'):
                                for j, part in enumerate(artifact.parts):
                                    logger.info(f"  Part {j}: {part}")
                                    if hasattr(part, 'root'):
                                        logger.info(f"    Part root: {part.root}")
                                        if hasattr(part.root, 'text'):
                                            logger.info(f"    Part text: {part.root.text}")
            
            # Check if response is an error
            if hasattr(response, 'error') and response.error:
                error_msg = f"A2A Agent Error: {getattr(response.error, 'message', 'Unknown error')}"
                if hasattr(response.error, 'data'):
                    error_msg += f" - Details: {response.error.data}"
                logger.error(f"A2A Agent returned error: {error_msg}")
                return A2AQueryResponse(
                    response=error_msg,
                    status="error"
                )
            
            # Check if response has result
            if not hasattr(response, 'root') or not hasattr(response.root, 'result'):
                return A2AQueryResponse(
                    response="A2A Agent returned an invalid response format",
                    status="error"
                )
            
            response_text = ""
            if getattr(response.root.result, "artifacts", None):
                for artifact in response.root.result.artifacts:
                    if getattr(artifact, "parts", None):
                        for part in artifact.parts:
                            # Handle both dict-like and typed Part objects
                            try:
                                if hasattr(part, "kind") and part.kind == "text":
                                    response_text += getattr(part, "text", "") + "\n"
                                elif hasattr(part, "root") and hasattr(part.root, "text"):
                                    response_text += getattr(part.root, "text", "") + "\n"
                                else:
                                    # Best-effort stringify fallback
                                    response_text += str(getattr(part, "text", part)) + "\n"
                            except Exception:
                                response_text += str(part) + "\n"
            
            # Safely extract task and context IDs
            try:
                self.current_task_id = getattr(response.root.result, 'id', None)
                self.current_context_id = getattr(response.root.result, 'context_id', None)
            except Exception:
                pass
            
            return A2AQueryResponse(
                response=response_text.strip(),
                task_id=self.current_task_id,
                context_id=self.current_context_id,
                status="completed"
            )
            
        except Exception as e:
            logger.error(f"Error querying A2A agent: {e}")
            return A2AQueryResponse(
                response=f"Error communicating with A2A agent: {str(e)}",
                status="error"
            )


# Global A2A client manager instance
a2a_client_manager = A2AClientManager()


def analyze_user_request(state: Dict[str, Any], model) -> Dict[str, Any]:
    """Analyze user request to determine if A2A agent is needed."""
    messages = state["messages"]
    last_message = messages[-1]
    
    if not isinstance(last_message, HumanMessage):
        return {
            "messages": [AIMessage(content="I'm here to help coordinate with the A2A agent.")],
            "needs_a2a_agent": False
        }
    
    analysis_prompt = ChatPromptTemplate.from_messages([
        ("system", """You are an intelligent coordinator that decides when to use the A2A agent.

The A2A agent has these capabilities:
- Web search for current information
- Academic paper research (ArXiv)
- Document retrieval from loaded files (RAG)
- Multi-tool orchestration
- Real-time information gathering

IMPORTANT: The A2A agent has access to a document called "The Birth of Eidon.pdf" in its RAG system.

Analyze the user's request and respond with:
1. "USE_A2A: [specific query]" - if A2A agent should be used (especially for questions about Eidon, The Birth of Eidon, or document content)
2. "DIRECT: [your response]" - if you can respond directly with general knowledge
3. "CLARIFY: [clarification question]" - if you need more information

SPECIAL RULES:
- ANY question about "Eidon", "The Birth of Eidon", or content from that document should use A2A agent
- Questions about characters, events, or details from "The Birth of Eidon" should use RAG
- Web search questions (current events, general facts) can be direct
- Academic research questions should use A2A agent

Be specific about what query to send to the A2A agent."""),
        ("user", "{user_request}")
    ])
    
    analysis_chain = analysis_prompt | model | StrOutputParser()
    analysis = analysis_chain.invoke({"user_request": last_message.content})
    
    if analysis.startswith("USE_A2A:"):
        a2a_query = analysis.replace("USE_A2A:", "").strip()
        return {
            "messages": [AIMessage(content=f"🤖 I'll coordinate with the A2A agent to help you with: {a2a_query}")],
            "coordinator_analysis": analysis,
            "needs_a2a_agent": True,
            "a2a_query": a2a_query
        }
    elif analysis.startswith("DIRECT:"):
        direct_response = analysis.replace("DIRECT:", "").strip()
        return {
            "messages": [AIMessage(content=direct_response)],
            "coordinator_analysis": analysis,
            "needs_a2a_agent": False
        }
    elif analysis.startswith("CLARIFY:"):
        clarification = analysis.replace("CLARIFY:", "").strip()
        return {
            "messages": [AIMessage(content=clarification)],
            "coordinator_analysis": analysis,
            "needs_a2a_agent": False
        }
    else:
        return {
            "messages": [AIMessage(content="I'm here to help coordinate with the A2A agent.")],
            "needs_a2a_agent": False
        }


def route_based_on_analysis(state: Dict[str, Any]):
    """Route based on the analysis of user request."""
    if state.get("needs_a2a_agent", False):
        return "a2a_tool"
    return END


def a2a_tool_executor(state: Dict[str, Any]) -> Dict[str, Any]:
    """Execute A2A agent query using the tool."""
    a2a_query = state.get("a2a_query", "")
    
    tool_message = ToolMessage(
        content=f"Querying A2A agent: {a2a_query}",
        tool_call_id="a2a_query",
        name="query_a2a_agent"
    )
    
    return {
        "messages": [tool_message],
        "a2a_responses": [a2a_query]
    }


def build_a2a_coordinator_graph(model):
    """Build the A2A coordinator graph."""
    graph = StateGraph(A2ACoordinatorState)
    
    graph.add_node("analyze", lambda state: analyze_user_request(state, model))
    graph.add_node("a2a_tool", a2a_tool_executor)
    
    graph.set_entry_point("analyze")
    
    graph.add_conditional_edges(
        "analyze",
        route_based_on_analysis,
        {"a2a_tool": "a2a_tool", END: END}
    )
    
    graph.add_edge("a2a_tool", END)
    
    return graph.compile()


class A2ACoordinatorAgent:
    """A2A Coordinator Agent that communicates with the main A2A agent."""
    
    def __init__(self, model_name: str = None):
        model_name = model_name or os.getenv('TOOL_LLM_NAME', 'gpt-4o-mini')
        
        self.model = ChatOpenAI(
            model=model_name,
            openai_api_key=os.getenv('OPENAI_API_KEY'),
            openai_api_base=os.getenv('TOOL_LLM_URL', 'https://api.openai.com/v1'),
            temperature=0,
        )
        self.graph = build_a2a_coordinator_graph(self.model)
        
    async def initialize(self):
        """Initialize the A2A client connection."""
        return await a2a_client_manager.initialize()
    
    async def close(self):
        """Close underlying HTTP resources."""
        await a2a_client_manager.close()
    
    def process_query(self, query: str):
        """Process a user query through the coordinator."""
        inputs = {
            "messages": [HumanMessage(content=query)],
            "a2a_responses": [],
            "current_task_id": None,
            "current_context_id": None,
            "coordinator_analysis": None,
            "needs_a2a_agent": False,
            "a2a_query": None,
        }
        
        result = self.graph.invoke(inputs)
        return result
    
    async def query_a2a_agent_directly(self, query: str) -> str:
        """Directly query the A2A agent (bypassing the coordinator logic)."""
        response = await a2a_client_manager.query_a2a_agent(query)
        return response.response
    
    def get_agent_info(self):
        """Get information about the A2A agent capabilities."""
        if a2a_client_manager.agent_card:
            return {
                "name": a2a_client_manager.agent_card.name,
                "description": a2a_client_manager.agent_card.description,
                "skills": [skill.name for skill in a2a_client_manager.agent_card.skills],
                "capabilities": a2a_client_manager.agent_card.capabilities
            }
        return None


class A2ACoordinatorInterface:
    """Terminal interface for the A2A Coordinator Agent."""
    
    def __init__(self):
        self.agent = A2ACoordinatorAgent()
        
    async def start_interactive_session(self):
        """Start an interactive session with the A2A coordinator agent."""
        success = await self.agent.initialize()
        if not success:
            print("❌ Failed to initialize A2A coordinator agent")
            return
        
        agent_info = self.agent.get_agent_info()
        if agent_info:
            print(f"✅ Connected to A2A agent: {agent_info['name']}")
            print(f"📝 Description: {agent_info['description']}")
            print(f"🛠️  Skills: {', '.join(agent_info['skills'])}")
        
        print("\n🤖 A2A Coordinator Agent")
        print("=" * 50)
        print("Type your questions below. Type 'quit' to exit.")
        print("The coordinator will decide when to use the A2A agent.")
        print("=" * 50)
        
        try:
            while True:
                try:
                    user_input = input("\n👤 You: ").strip()
                    
                    if user_input.lower() in ['quit', 'exit', 'q']:
                        print("👋 Goodbye!")
                        break
                    
                    if not user_input:
                        continue
                    
                    print("🤖 Coordinator is analyzing your request...")
                    
                    result = self.agent.process_query(user_input)
                    
                    if result.get("messages"):
                        last_message = result["messages"][-1]
                        if isinstance(last_message, AIMessage):
                            print(f"\n🤖 Coordinator: {last_message.content}")
                        elif isinstance(last_message, ToolMessage):
                            print(f"\n🔗 {last_message.content}")
                            
                            if "a2a_query" in last_message.tool_call_id:
                                print("🔄 Executing A2A agent query...")
                                a2a_query = result.get("a2a_query") or user_input
                                a2a_response = await self.agent.query_a2a_agent_directly(a2a_query)
                                print(f"\n🤖 A2A Agent Response:\n{a2a_response}")
                    
                    if result.get("coordinator_analysis"):
                        print(f"\n📊 Analysis: {result['coordinator_analysis']}")
                    
                except KeyboardInterrupt:
                    print("\n👋 Goodbye!")
                    break
                except Exception as e:
                    print(f"\n❌ Error: {e}")
                    logger.error(f"Error during interaction: {e}", exc_info=True)
        finally:
            await self.agent.close()


async def run_interactive_session():
    """Run an interactive session with the A2A coordinator agent."""
    interface = A2ACoordinatorInterface()
    await interface.start_interactive_session()


if __name__ == "__main__":
    asyncio.run(run_interactive_session())
