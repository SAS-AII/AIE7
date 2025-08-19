<p align = "center" draggable="false" ><img src="https://github.com/AI-Maker-Space/LLM-Dev-101/assets/37101144/d1343317-fa2f-41e1-8af1-1dbb18399719" 
     width="200px"
     height="auto"/>
</p>

## <h1 align="center" id="heading">Session 15: Build & Serve an A2A Endpoint for Our LangGraph Agent</h1>

| 🤓 Pre-work | 📰 Session Sheet | ⏺️ Recording     | 🖼️ Slides        | 👨‍💻 Repo         | 📝 Homework      | 📁 Feedback       |
|:-----------------|:-----------------|:-----------------|:-----------------|:-----------------|:-----------------|:-----------------|
| [Session 15: Pre-Work](https://www.notion.so/Session-15-Agent2Agent-Protocol-Agent-Ops-247cd547af3d8066bc5be493bc0c7eda?source=copy_link#247cd547af3d81369191e4e6cd62f875)| [Session 15: Agent2Agent Protocol & Agent Ops](https://www.notion.so/Session-15-Agent2Agent-Protocol-Agent-Ops-247cd547af3d8066bc5be493bc0c7eda) | [Recording!](https://us02web.zoom.us/rec/share/lgZHp8jqB5D5ytsi1gKH-wwdoz6fX0yBlJFOz5tuoGa1TMU0x7e9rKkkH4a75uUx.RC9C31cDG5Bl4UR2) (mttc.$6G)| [Session 15 Slides](https://www.canva.com/design/DAGv5Xxl3Vw/CRpCrhpika6yPjcQHwB_MQ/edit?utm_content=DAGv5Xxl3Vw&utm_campaign=designshare&utm_medium=link2&utm_source=sharebutton) | You are here! | [Session 15 Assignment: A2A](https://forms.gle/RPC6sNh2WXE6984j9) | [AIE7 Feedback 8/12](https://forms.gle/AZT2usWxqzfa1JNc8)

# A2A Protocol Implementation with LangGraph

This session focuses on implementing the **A2A (Agent-to-Agent) Protocol** using LangGraph, featuring intelligent helpfulness evaluation and multi-turn conversation capabilities.

## 🎯 Learning Objectives

By the end of this session, you'll understand:

- **🔄 A2A Protocol**: How agents communicate and evaluate response quality

## 🧠 A2A Protocol with Helpfulness Loop

The core learning focus is this intelligent evaluation cycle:

```mermaid
graph TD
    A["👤 User Query"] --> B["🤖 Agent Node<br/>(LLM + Tools)"]
    B --> C{"🔍 Tool Calls<br/>Needed?"}
    C -->|"Yes"| D["⚡ Action Node<br/>(Tool Execution)"]
    C -->|"No"| E["🎯 Helpfulness Node<br/>(A2A Evaluation)"]
    D --> F["🔧 Execute Tools"]
    F --> G["📊 Tavily Search<br/>(Web Results)"]
    F --> H["📚 ArXiv Search<br/>(Academic Papers)"]  
    F --> I["📄 RAG Retrieval<br/>(Document Search)"]
    G --> B
    H --> B
    I --> B
    E --> J{"✅ Is Response<br/>Helpful?"}
    J -->|"Yes (Y)"| K["🏁 END<br/>(Task Complete)"]
    J -->|"No (N)"| L{"🔄 Loop Count<br/>< 10?"}
    L -->|"Yes"| B
    L -->|"No"| K
    
    style A fill:#1e3a5f,stroke:#ffffff,stroke-width:3px,color:#ffffff
    style B fill:#4a148c,stroke:#ffffff,stroke-width:3px,color:#ffffff
    style C fill:#0d47a1,stroke:#ffffff,stroke-width:3px,color:#ffffff
    style D fill:#1b5e20,stroke:#ffffff,stroke-width:3px,color:#ffffff
    style E fill:#e65100,stroke:#ffffff,stroke-width:3px,color:#ffffff
    style F fill:#2e7d32,stroke:#ffffff,stroke-width:3px,color:#ffffff
    style G fill:#00695c,stroke:#ffffff,stroke-width:3px,color:#ffffff
    style H fill:#4527a0,stroke:#ffffff,stroke-width:3px,color:#ffffff
    style I fill:#283593,stroke:#ffffff,stroke-width:3px,color:#ffffff
    style J fill:#2e7d32,stroke:#ffffff,stroke-width:3px,color:#ffffff
    style K fill:#c62828,stroke:#ffffff,stroke-width:3px,color:#ffffff
    style L fill:#f57c00,stroke:#ffffff,stroke-width:3px,color:#ffffff
```

# Build 🏗️

Complete the following tasks to understand A2A protocol implementation:

## 🚀 Quick Start

```bash
# Setup and run
./quickstart.sh
```

```bash
# Start LangGraph server
uv run python -m app
```

```bash
# Test the A2A Serer
uv run python app/test_client.py
```

### 🏗️ Activity #1:

Build a LangGraph Graph to "use" your application.

Do this by creating a Simple Agent that can make API calls to the 🤖Agent Node above through the A2A protocol. 

### ✅ Activity #2:

**Execute the LangGraph A2A Coordinator Agent**

The `a2a_coordinator_agent.py` demonstrates how to build a LangGraph graph that intelligently coordinates with the main A2A agent through the A2A protocol.

#### 🚀 Quick Execution Steps:

1. **Start the Main A2A Agent Server** (in one terminal):
   ```bash
   uv run python -m app
   ```
   This starts the main A2A agent on `http://localhost:10000`

2. **Run the A2A Coordinator Agent** (in another terminal):
   ```bash
   uv run python app/a2a_coordinator_agent.py
   ```

3. **Interactive Session**: The coordinator will:
   - Connect to the main A2A agent automatically
   - Analyze your requests to decide when to use A2A capabilities
   - Route queries about "Eidon", "The Birth of Eidon", or document content to the A2A agent
   - Provide direct responses for general knowledge questions

#### 🎯 Example Queries to Test:

- **A2A Agent Queries** (will use the main agent):
  - "Tell me about Eidon from The Birth of Eidon"
  - "What are the main characters in The Birth of Eidon?"
  - "Search for recent AI research papers"
  - "Find information about current AI developments"

- **Direct Coordinator Queries** (will respond directly):
  - "What is the weather like?"
  - "Explain basic machine learning concepts"
  - "How do I make coffee?"

#### 🔧 Key Features:

- **Intelligent Routing**: Analyzes requests to determine when A2A agent is needed
- **A2A Protocol Integration**: Communicates with main agent via HTTP/JSON
- **Multi-turn Conversations**: Maintains context across interactions
- **Error Handling**: Graceful fallbacks when A2A agent is unavailable
- **Real-time Streaming**: Supports streaming responses from A2A agent

#### 🛠️ Technical Architecture:

```
User Query → Coordinator Analysis → Route Decision → A2A Agent (if needed) → Response
```

The coordinator uses LangGraph's conditional routing to decide between:
- **Direct Response**: For general knowledge questions
- **A2A Agent Query**: For specialized tasks requiring tools (web search, RAG, academic research)


### ❓ Question #1:

What are the core components of an `AgentCard`?

### ✅ Answer

So, an AgentCard is basically like a digital business card for AI agents, it has several key components that make it work:

**Name and Description**: Every AgentCard needs a name (like "General Purpose Agent") and a description that explains what the agent does. In our project, it's described as "A helpful AI assistant with web search, academic paper search, and document retrieval capabilities".

**URL and Version**: The card includes the agent's endpoint URL (like `http://localhost:10000/`) and a version number (like "1.0.0") so other agents know where to find it and what version they're talking to.

**Capabilities**: This part describes what the agent can do at a high level. In our case, it shows things like `streaming=True` and `pushNotifications=True`, which tells other agents that this agent can stream responses and send push notifications.

**Skills**: This is probably the most important part - it lists the specific tools and abilities the agent has. In our project, it includes three main skills:
- Web Search Tool (for searching the internet)
- Academic Paper Search (for finding research papers on ArXiv)
- Document Retrieval (for searching through loaded PDF documents)

**Input/Output Modes**: The card specifies what types of content the agent can handle as input and output, like text and text/plain formats.

**Protocol Version**: It includes the A2A protocol version (like "0.3.0") so agents know which version of the protocol to use when communicating.

The AgentCard is basically how agents introduce themselves to each other and say "hey, this is what I can do, here's where you can find me, and here's how to talk to me". It's like a standardized way for agents to discover each other's capabilities without having to guess or try different things.


### ❓ Question #2:

Why is A2A (and other such protocols) important in your own words?

### ✅ Answer

A2A protocols are super important because they solve a fundamental problem in the AI world - how do different AI agents talk to each other in a standardized way?

Think about it like this: right now, every AI company and developer is building their own agents with their own ways of doing things. It's like having a bunch of people who all speak different languages trying to work together. Without a common protocol, agents can't really collaborate or share information effectively.

A2A (Agent-to-Agent) protocol provides this common language. It's like creating a universal translator for AI agents. With A2A, any agent can discover what other agents can do, send them requests, and get responses back in a predictable format. This means you can build specialized agents for different tasks and have them work together seamlessly.

In our project, we can see this in action. We have a main A2A agent that can do web searches, academic research, and document retrieval. Then we built a coordinator agent that can analyze user requests and decide when to use the main agent's capabilities. They communicate through the A2A protocol, so the coordinator doesn't need to know the internal details of how the main agent works - it just sends requests and gets responses back.

This is huge for scalability and interoperability. Instead of building one massive agent that tries to do everything, you can build smaller, specialized agents and have them collaborate. A research agent can work with a data analysis agent, which can work with a visualization agent, and so on.

Plus, A2A protocols enable things like agent marketplaces where you can discover and use agents built by other people. It's like having an app store for AI agents, where you can find agents that do exactly what you need and plug them into your system.

The helpfulness evaluation loop in A2A is also really clever - it ensures that agents don't just respond, but they respond well. The agent evaluates its own responses and keeps improving them until they're actually helpful to the user. This quality control mechanism is crucial for building reliable AI systems.

So yeah, A2A protocols are basically the foundation for a future where AI agents can work together as a team, each bringing their own strengths to solve complex problems that no single agent could handle alone.

### 🚧 Advanced Build:

<details>
<summary>🚧 Advanced Build 🚧 (OPTIONAL - <i>open this section for the requirements</i>)</summary>

Use a different Agent Framework to **test** your application.

Do this by creating a Simple Agent that acts as different personas with different goals and have that Agent use your Agent through A2A. 

Example:

"You are an expert in Machine Learning, and you want to learn about what makes Kimi K2 so incredible. You are not satisfied with surface level answers, and you wish to have sources you can read to verify information."
</details>

## 📁 Implementation Details

For detailed technical documentation, file structure, and implementation guides, see:

**➡️ [app/README.md](./app/README.md)**

This contains:
- Complete file structure breakdown
- Technical implementation details
- Tool configuration guides
- Troubleshooting instructions
- Advanced customization options

# Ship 🚢

- Short demo showing running Client

# Share 🚀

- Explain the A2A protocol implementation
- Share 3 lessons learned about agent evaluation
- Discuss 3 lessons not learned (areas for improvement)

# Submitting Your Homework

## Main Homework Assignment

Follow these steps to prepare and submit your homework assignment:
1. Create a branch of your `AIE7` repo to track your changes. Example command: `git checkout -b s15-assignment`
2. Complete the activity above
3. Answer the questions above _in-line in this README.md file_
4. Record a Loom video reviewing the changes you made for this assignment and your comparison of the flows (Breakout Room Part #2 - Task 3).
5. Commit, and push your changes to your `origin` repository. _NOTE: Do not merge it into your main branch._
6. Make sure to include all of the following on your Homework Submission Form:
    + The GitHub URL to the `15_A2A_LANGGRAPH` folder _on your assignment branch (not main)_
    + The URL to your Loom Video
    + Your Three lessons learned/not yet learned
    + The URLs to any social media posts (LinkedIn, X, Discord, etc.) ⬅️ _easy Extra Credit points!_

### OPTIONAL: Advanced Build Assignment _(Can be done in lieu of the Main Homework Assignnment)_

Follow these steps to prepare and submit your homework assignment:
1. Create a branch of your `AIE7` repo to track your changes. Example command: `git checkout -b s015-assignment`
2. Complete the requirements for the Advanced Build
3. Record a Loom video reviewing the agent you built and demostrating in action
4. Commit, and push your changes to your `origin` repository. _NOTE: Do not merge it into your main branch._
5. Make sure to include all of the following on your Homework Submission Form:
    + The GitHub URL to the `15_A2A_LANGGRAPH` folder _on your assignment branch (not main)_
    + The URL to your Loom Video
    + Your Three lessons learned/not yet learned
    + The URLs to any social media posts (LinkedIn, X, Discord, etc.) ⬅️ _easy Extra Credit points!_
=======
