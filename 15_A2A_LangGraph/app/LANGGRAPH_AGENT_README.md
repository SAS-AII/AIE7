# 🤖 A2A Coordinator Agent

## Overview

The **A2A Coordinator Agent** is a sophisticated coordinator that demonstrates how to build a LangGraph graph that can "use" your main A2A agent through the A2A protocol. This agent acts as an intelligent router that analyzes user requests and decides when to leverage the capabilities of your main A2A agent.

## 🏗️ Architecture

```mermaid
graph TD
    A[User Query] --> B[Coordinator Analysis]
    B --> C{Needs A2A Agent?}
    C -->|Yes| D[A2A Protocol Call]
    C -->|No| E[Direct Response]
    D --> F[Main A2A Agent]
    F --> G[Web Search]
    F --> H[ArXiv Papers]
    F --> I[RAG Documents]
    G --> J[Response Processing]
    H --> J
    I --> J
    J --> K[Coordinated Response]
    E --> K
    K --> L[User]
```

## 🎯 Key Features

### 1. **Intelligent Request Analysis**
- Analyzes user queries to determine if A2A agent capabilities are needed
- Routes simple queries directly without A2A agent overhead
- Provides clarification requests when needed

### 2. **A2A Protocol Integration**
- Communicates with main A2A agent using standardized A2A protocol
- Maintains conversation context across multiple turns
- Handles task IDs and context IDs for proper conversation flow

### 3. **Multi-Tool Orchestration**
- Coordinates with A2A agent's web search capabilities
- Accesses academic paper research through ArXiv
- Utilizes document retrieval (RAG) functionality

### 4. **Robust Error Handling**
- Graceful fallback when A2A agent is unavailable
- Connection retry mechanisms
- Comprehensive logging and debugging

## 📁 File Structure

```
app/
├── a2a_coordinator_agent.py        # Main A2A coordinator agent implementation
├── test_langgraph_agent.py         # Comprehensive test suite
├── LANGGRAPH_AGENT_README.md       # This documentation
└── [existing files...]
```

## 🚀 Quick Start

### Prerequisites

1. **Main A2A Agent Running**: Ensure your main A2A agent is running on `http://localhost:10000`
2. **Environment Setup**: Same environment variables as main agent:
   ```bash
   OPENAI_API_KEY=your_openai_api_key
   TAVILY_API_KEY=your_tavily_api_key
   TOOL_LLM_NAME=gpt-4o-mini
   TOOL_LLM_URL=https://api.openai.com/v1
   ```

### Basic Usage

```python
from app.a2a_coordinator_agent import A2ACoordinatorAgent

# Initialize the agent
agent = A2ACoordinatorAgent()
await agent.initialize()

# Process a query
result = agent.process_query("What are the latest AI developments?")
```

### Interactive Session

```bash
# Start interactive demo
uv run python app/test_langgraph_agent.py interactive

# Or use the direct agent
uv run python app/a2a_coordinator_agent.py
```

## 🧪 Testing

### Run Complete Test Suite

```bash
uv run python app/test_langgraph_agent.py
```

### View Usage Guide

```bash
uv run python app/test_langgraph_agent.py guide
```

## 🔧 Implementation Details

### Core Components

#### 1. **A2ACoordinatorAgent Class**
```python
class A2ACoordinatorAgent:
    """A2A Coordinator Agent that communicates with the main A2A agent."""
    
    def __init__(self, model_name: str = None):
        model_name = model_name or os.getenv('TOOL_LLM_NAME', 'gpt-4o-mini')
        self.model = ChatOpenAI(model=model_name, temperature=0)
        self.graph = build_a2a_coordinator_graph(self.model)
```

#### 2. **State Management**
```python
class A2ACoordinatorState(TypedDict):
    messages: Annotated[List, add_messages]
    a2a_responses: List[str]
    current_task_id: Optional[str]
    current_context_id: Optional[str]
    coordinator_analysis: Optional[str]
    needs_a2a_agent: bool
```

#### 3. **Request Analysis Node**
```python
def analyze_user_request(state: Dict[str, Any], model) -> Dict[str, Any]:
    """Analyze user request to determine if A2A agent is needed."""
    # Uses LLM to analyze request and decide routing
```

### Graph Structure

```python
def build_a2a_coordinator_graph(model):
    graph = StateGraph(A2ACoordinatorState)
    
    # Add nodes
    graph.add_node("analyze", lambda state: analyze_user_request(state, model))
    graph.add_node("a2a_tool", a2a_tool_executor)
    
    # Set entry point
    graph.set_entry_point("analyze")
    
    # Add conditional edges
    graph.add_conditional_edges(
        "analyze",
        route_based_on_analysis,
        {"a2a_tool": "a2a_tool", END: END}
    )
    
    return graph.compile()
```

## 📋 Example Queries

### Queries That Use A2A Agent

| Query Type | Example | Expected Behavior |
|------------|---------|-------------------|
| **Web Search** | "What are the latest AI developments?" | Routes to A2A agent for web search |
| **Academic Papers** | "Find recent papers about transformers" | Routes to A2A agent for ArXiv search |
| **Document Retrieval** | "What do the policy documents say?" | Routes to A2A agent for RAG |
| **Complex Queries** | "Compare recent research with industry trends" | Routes to A2A agent for multi-tool orchestration |

### Queries Handled Directly

| Query Type | Example | Expected Behavior |
|------------|---------|-------------------|
| **Simple Questions** | "Hello, how are you?" | Coordinator responds directly |
| **Basic Math** | "What is 2+2?" | Coordinator responds directly |
| **General Chat** | "Tell me a joke" | Coordinator responds directly |
| **Clarification** | "Can you help me?" | Coordinator asks for clarification |

## 🔍 Understanding the Flow

### 1. **Request Analysis**
```
User: "What are the latest AI developments?"
↓
Coordinator analyzes request
↓
Determines A2A agent capabilities needed
↓
Routes to A2A agent
```

### 2. **A2A Agent Processing**
```
A2A Agent receives query
↓
Determines which tools to use (web search, papers, RAG)
↓
Executes tools and processes results
↓
Evaluates helpfulness (A2A protocol feature)
↓
Returns response
```

### 3. **Response Coordination**
```
A2A Agent response received
↓
Coordinator processes response
↓
Returns coordinated response to user
```

## 🛠️ Advanced Usage

### Custom Analysis Prompts

You can customize the analysis logic by modifying the `analyze_user_request` function:

```python
def custom_analyze_user_request(state: Dict[str, Any], model) -> Dict[str, Any]:
    # Your custom analysis logic here
    pass
```

### Direct A2A Agent Access

Bypass the coordinator for direct A2A agent queries:

```python
# Direct query to A2A agent
response = await agent.query_a2a_agent_directly("Find papers on transformers")
```

### Multi-Turn Conversations

The agent maintains context across conversation turns:

```python
# First query
result1 = agent.process_query("What are the latest AI developments?")

# Follow-up query (maintains context)
result2 = agent.process_query("Can you find more specific information about that?")
```

## 🔧 Configuration Options

### Model Configuration

```python
# Use different model
agent = A2ALangGraphAgent(model_name="gpt-4")

# Custom temperature
agent = A2ALangGraphAgent(model_name="gpt-4o-mini")
agent.model.temperature = 0.1
```

### A2A Agent URL

```python
# Custom A2A agent URL
a2a_client_manager = A2AClientManager(base_url="http://localhost:8080")
```

## 🐛 Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| **Connection Failed** | A2A agent not running | Start main A2A agent: `uv run python -m app` |
| **API Key Errors** | Missing environment variables | Check `.env` file and API keys |
| **Timeout Errors** | Slow A2A agent responses | Increase timeout in `A2AClientManager` |
| **Import Errors** | Missing dependencies | Run `uv sync` to install dependencies |

### Debug Mode

Enable detailed logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Testing Connection

```python
# Test A2A agent connection
success = await agent.initialize()
if success:
    print("✅ Connected to A2A agent")
else:
    print("❌ Failed to connect")
```

## 📊 Performance Considerations

### Optimization Tips

1. **Connection Pooling**: The `A2AClientManager` reuses connections
2. **Async Operations**: All A2A queries are async for better performance
3. **Caching**: Consider implementing response caching for repeated queries
4. **Batch Processing**: Process multiple queries efficiently

### Monitoring

Monitor these metrics:
- Connection success rate
- A2A agent response times
- Coordinator analysis accuracy
- Error rates and types

## 🔮 Future Enhancements

### Potential Improvements

1. **Response Caching**: Cache A2A agent responses for repeated queries
2. **Load Balancing**: Support multiple A2A agent instances
3. **Advanced Routing**: More sophisticated request analysis
4. **Streaming Support**: Real-time response streaming
5. **Custom Tools**: Add coordinator-specific tools

### Extensibility

The architecture is designed for easy extension:

```python
# Add custom analysis logic
def custom_analysis(state, model):
    # Your custom logic
    pass

# Add custom routing
def custom_routing(state):
    # Your custom routing logic
    pass
```

## 📚 Learning Resources

### Related Documentation

- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [A2A Protocol Specification](https://github.com/a2a-protocol/spec)
- [LangChain Tools](https://python.langchain.com/docs/modules/tools/)

### Code Examples

See the test files for comprehensive examples:
- `test_langgraph_agent.py` - Complete test suite
- `a2a_langgraph_agent.py` - Main implementation with examples

## 🤝 Contributing

When contributing to this agent:

1. **Follow LangGraph Best Practices**: Use proper state management and async patterns
2. **Maintain A2A Protocol Compliance**: Ensure proper protocol implementation
3. **Add Tests**: Include tests for new features
4. **Update Documentation**: Keep this README current

## 📄 License

This implementation follows the same license as the main A2A agent project.

---

This A2A LangGraph Agent demonstrates advanced patterns for building intelligent coordinators that can leverage the capabilities of specialized A2A agents through standardized protocols.
