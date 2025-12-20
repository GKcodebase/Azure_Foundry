# Agentic AI Development Guide: Azure Foundry Projects

This comprehensive guide covers all the Agentic AI projects in the Labfiles folder, explaining both the theory and code implementation for each.

---

## Table of Contents

1. [Project 01: Agent Fundamentals](#project-01-agent-fundamentals)
2. [Project 02: Build AI Agent with Code Interpreter](#project-02-build-ai-agent-with-code-interpreter)
3. [Project 03: Agent Custom Functions](#project-03-agent-custom-functions)
4. [Project 03b: Multi-Agent Solution with Triage](#project-03b-multi-agent-solution-with-triage)
5. [Project 03c: Agent Tools with MCP](#project-03c-agent-tools-with-mcp)
6. [Project 03d: Local MCP Server Tools](#project-03d-local-mcp-server-tools)
7. [Project 04: Agent Framework](#project-04-agent-framework)
8. [Project 05: Agent Orchestration](#project-05-agent-orchestration)
9. [Project 06: Remote Agents with A2A](#project-06-remote-agents-with-a2a)

---

## Project 01: Agent Fundamentals

### Location
`Labfiles/01-agent-fundamentals/`

### Theory
This project introduces the **foundational concepts** of AI agents:

**What is an AI Agent?**
- An AI agent is an autonomous system that uses an LLM (Large Language Model) as its core reasoning engine
- Agents can perceive their environment, make decisions, and take actions
- They can be provided with tools and knowledge to extend their capabilities

**Key Concepts:**
1. **Agent Definition**: An AI assistant that can understand instructions and respond intelligently
2. **Grounding**: Providing agents with context/knowledge (e.g., company policies) to base responses on
3. **Tools**: Capabilities an agent can use (e.g., Code Interpreter, file upload, code generation)
4. **Playground**: An interactive interface to test and experiment with agents

**Core Components:**
- **Instructions**: Define the agent's role and behavior
- **Tools**: Extend agent capabilities (file search, code execution, custom functions)
- **Knowledge Base**: Grounding data (documents, policies) that inform agent responses

### Code Implementation
This project is **portal-based** (UI-driven in Azure Foundry portal):

**Steps:**
1. Create a Foundry project and agent in the portal
2. Upload an Expenses Policy document as knowledge base
3. Configure instructions: "You are an AI assistant for corporate expenses..."
4. Add tools:
   - **File search** tool for the policy document
   - **Code interpreter** for generating Python code
5. Test in the playground

**Example Interaction:**
```
User: "What's the maximum I can claim for meals?"
→ Agent searches the document and responds based on policy

User: "I'd like to submit a claim for a meal"
→ Agent asks for email, description, and amount
→ Uses code interpreter to create a text file for download
```

---

## Project 02: Build AI Agent with Code Interpreter

### Location
`Labfiles/02-build-ai-agent/Python/`

### Theory
This project demonstrates **programmatic agent creation** using the **Code Interpreter Tool**.

**What is Code Interpreter?**
- A built-in tool that allows agents to write and execute Python code dynamically
- Agents can analyze data, create visualizations, and perform complex calculations
- No pre-written code needed—the agent generates code as needed

**Architecture:**
```
User Prompt
    ↓
Agent Client (connects to Foundry)
    ↓
Agent with Code Interpreter Tool
    ↓
LLM generates Python code
    ↓
Code Interpreter executes it
    ↓
Results returned to user
```

**Key Benefits:**
- Dynamic code generation for flexible problem-solving
- No security risk—code runs in a sandboxed environment
- Agent can adapt to various data analysis tasks

### Code Implementation

**File: [agent.py](Labfiles/02-build-ai-agent/Python/agent.py)**

```python
from agent_framework import AgentClient, CodeInterpreterTool

# Load environment variables
project_endpoint = os.getenv("PROJECT_ENDPOINT")
model_deployment = os.getenv("MODEL_DEPLOYMENT_NAME")

# Connect to the Agent client
with AgentClient(endpoint=project_endpoint, deployment=model_deployment) as agent_client:
    
    # Create a Code Interpreter Tool with data file
    code_tool = agent_client.create_tool(
        tool=CodeInterpreterTool(
            name="Code Interpreter",
            description="A tool to analyze customer feedback data",
            file_paths=[file_path]  # Pass the data file
        )
    )
    
    # Create a thread (conversation session)
    thread = agent_client.create_thread(
        instructions="You are an AI agent that analyzes customer feedback...",
        tools=[code_tool],
        name="Feedback Analysis Agent"
    )
    
    # Send user prompts
    while True:
        user_prompt = input("Enter a prompt: ")
        response = thread.send_message(user_prompt)
        print(f"Agent Response: {response.choices[0].message.text}")
    
    # Get conversation history
    history = thread.get_messages()
    for msg in history:
        print(f"{msg.author_name}: {msg.text}")
```

**Key Concepts:**
- **AgentClient**: Main interface to communicate with the agent service
- **CodeInterpreterTool**: Tool that enables dynamic code execution
- **Thread**: Conversation session that maintains context
- **send_message()**: Submits user prompts to the agent
- **get_messages()**: Retrieves conversation history

---

## Project 03: Agent Custom Functions

### Location
`Labfiles/03-ai-agent-functions/Python/`

### Theory
This project shows how to extend agents with **custom functions** as tools.

**What are Custom Functions?**
- User-defined functions that agents can call autonomously
- Allows agents to interact with external systems
- Functions must be registered and passed to the agent

**Use Case: Technical Support Agent**
- Agent gathers issue details from user
- Agent automatically calls `submit_support_ticket()` function
- Function creates a ticket file with auto-generated ID
- Agent confirms ticket submission to user

**Function Design Pattern:**
```
Agent receives user input
    ↓
Agent decides to use custom function
    ↓
Agent calls function with appropriate parameters
    ↓
Function executes business logic
    ↓
Function returns result to agent
    ↓
Agent responds to user
```

### Code Implementation

**File: [user_functions.py](Labfiles/03-ai-agent-functions/Python/user_functions.py)**

```python
import json
from pathlib import Path
import uuid

def submit_support_ticket(email_address: str, description: str) -> str:
    """Creates a support ticket file with auto-generated ID"""
    
    # Generate unique ticket number
    ticket_number = str(uuid.uuid4()).replace('-', '')[:6]
    file_name = f"ticket-{ticket_number}.txt"
    
    # Create ticket file
    file_path = Path(__file__).parent / file_name
    text = f"""Support ticket: {ticket_number}
Submitted by: {email_address}
Description:
{description}"""
    
    file_path.write_text(text)
    
    # Return JSON response
    return json.dumps({
        "message": f"Support ticket {ticket_number} submitted. File: {file_name}"
    })

# Register function as a tool
user_functions = {submit_support_ticket}
```

**File: agent.py (snippet)**

```python
from azure.ai.agents import AgentsClient
from azure.ai.agents.models import FunctionTool, ToolSet

# Create function tool
functions = FunctionTool(user_functions)
toolset = ToolSet()
toolset.add(functions)

# Create agent with tools
agent = agents_client.create_agent(
    model=model_deployment,
    name="support-agent",
    instructions="""You are a technical support agent.
                    Get customer email and issue description.
                    Submit a support ticket using the function.
                    Confirm the ticket file name to the user.""",
    toolset=toolset
)

# Enable automatic function calling
agent_client.enable_auto_function_calls(toolset)
```

**Key Concepts:**
- **FunctionTool**: Wraps Python functions for agent use
- **ToolSet**: Collection of tools available to an agent
- **enable_auto_function_calls()**: Allows agent to call functions automatically
- **Type hints**: Required for functions to work with agents

---

## Project 03b: Multi-Agent Solution with Triage

### Location
`Labfiles/03b-build-multi-agent-solution/Python/`

### Theory
This project demonstrates **connected agents** that work together to solve complex problems.

**Architecture Pattern: Ticket Triage System**

```
Support Ticket Input
    ↓
┌─────────────────────────────────────┐
│   Triage Agent (Main Orchestrator)  │
└──────────┬──────────────────────────┘
           │
      Uses Connected Agents:
    ┌─────────────────────────────────┐
    │  Priority Agent                 │
    │  → Analyzes urgency            │
    │  → Outputs: High/Medium/Low    │
    └─────────────────────────────────┘
    ┌─────────────────────────────────┐
    │  Assignment Agent               │
    │  → Suggests team              │
    │  → Outputs: Team name         │
    └─────────────────────────────────┘
    ┌─────────────────────────────────┐
    │  Effort Agent                   │
    │  → Estimates hours needed      │
    │  → Outputs: Effort estimate    │
    └─────────────────────────────────┘
```

**Key Concept: Connected Agents**
- Specialized agents that focus on specific tasks
- Can be invoked as tools by other agents
- Each has its own instructions and context
- Results from one feed into the overall process

### Code Implementation

**File: [agent_triage.py](Labfiles/03b-build-multi-agent-solution/Python/agent_triage.py)**

```python
from agent_framework import AgentsClient, SequentialBuilder

# Initialize agents client
agents_client = AgentsClient(
    endpoint=project_endpoint,
    credential=AzureCliCredential()
)

# Create specialized agents
priority_agent = agents_client.create_agent(
    model=model_deployment,
    name="priority-agent",
    instructions="Analyze support tickets and assign priority level..."
)

assign_agent = agents_client.create_agent(
    model=model_deployment,
    name="assign-agent",
    instructions="Assign tickets to appropriate teams..."
)

effort_agent = agents_client.create_agent(
    model=model_deployment,
    name="effort-agent",
    instructions="Estimate effort required to resolve tickets..."
)

# Create connected agent tools
priority_tool = agents_client.create_connected_agent_tool(
    agent=priority_agent,
    name="Priority Agent Tool",
    description="A tool to prioritize support tickets"
)

assign_tool = agents_client.create_connected_agent_tool(
    agent=assign_agent,
    name="Assign Agent Tool",
    description="A tool to assign support tickets"
)

effort_tool = agents_client.create_connected_agent_tool(
    agent=effort_agent,
    name="Effort Agent Tool",
    description="A tool to estimate effort"
)

# Create main triage agent with tools
triage_agent = agents_client.create_agent(
    model=model_deployment,
    name="triage-agent",
    instructions="""You are a support ticket triage agent.
                    Use the priority, assign, and effort tools
                    to fully process each support ticket."""
)

# Create thread and use tools
thread = agents_client.threads.create_agent_thread(
    agent=triage_agent,
    tools=[priority_tool, assign_tool, effort_tool]
)

# Send ticket to triage
response = thread.send_message("Process this support ticket: ...")
```

**Key Concepts:**
- **Specialized agents**: Each handles one aspect of the problem
- **Connected agent tools**: Reference to other agents as callable tools
- **Orchestration**: Main agent coordinates tool usage
- **Scalability**: Easy to add more specialized agents

---

## Project 03c: Agent Tools with MCP

### Location
`Labfiles/03c-use-agent-tools-with-mcp/Python/`

### Theory
**MCP (Model Context Protocol)** is a standard for connecting agents to external tools and data.

**What is MCP?**
- Industry standard protocol for AI model interactions
- Enables agents to access external services (APIs, databases, documentation)
- Standardized interface for tool discovery and execution
- Multiple cloud providers support MCP

**MCP Benefits:**
- **Standardization**: Same protocol across different services
- **Security**: Approval modes for sensitive operations
- **Discovery**: Agents can discover available tools
- **Integration**: Connect to Microsoft Docs, databases, APIs, etc.

**MCP Server Examples:**
- Microsoft Docs (search documentation)
- GitHub repositories
- Company databases
- REST APIs
- Internal tools

### Code Implementation

**File: [client.py](Labfiles/03c-use-agent-tools-with-mcp/Python/client.py)**

```python
from azure.ai.agents import AgentsClient
from azure.ai.agents.models import McpTool, ToolSet

# Initialize agent client
agents_client = AgentsClient(
    endpoint=project_endpoint,
    credential=DefaultAzureCredential()
)

# Configure MCP server
mcp_server_url = "https://learn.microsoft.com/api/mcp"
mcp_server_label = "mslearn"

# Create MCP tool
mcp_tool = McpTool(
    server_label=mcp_server_label,
    server_url=mcp_server_url
)

# Set approval mode (never = auto-approve)
mcp_tool.set_approval_mode("never")

# Create toolset
toolset = ToolSet()
toolset.add(mcp_tool)

# Create agent with MCP tool
agent = agents_client.create_agent(
    model=model_deployment,
    name="my-mcp-agent",
    instructions="""You have access to an MCP server.
                    Use the available MCP tools to answer questions
                    and search Microsoft documentation."""
)

# Create thread
thread = agents_client.threads.create()

# Send message
message = agents_client.messages.create(
    thread_id=thread.id,
    role="user",
    content="How do I use Azure AI Foundry?"
)

# Process run with MCP tools
run = agents_client.runs.create_and_process(
    thread_id=thread.id,
    agent_id=agent.id,
    toolset=toolset
)

# Check status
print(f"Run completed with status: {run.status}")

# Display tool calls made
for step in agents_client.run_steps.list(
    thread_id=thread.id,
    run_id=run.id
):
    if step.get("step_details", {}).get("tool_calls"):
        print("MCP Tool calls made:")
        for call in step["step_details"]["tool_calls"]:
            print(f"  - {call.get('name')}")
```

**Key Concepts:**
- **McpTool**: Represents connection to MCP server
- **server_url**: Location of MCP server
- **server_label**: Identifier for the MCP server
- **set_approval_mode()**: Control automatic function execution
- **run_steps**: Track which tools agent used and how

---

## Project 03d: Local MCP Server Tools

### Location
`Labfiles/03d-use-local-mcp-server-tools/Python/`

### Theory
This project shows how to **create a custom MCP server** that agents can use.

**MCP Server Basics:**
- Server exposes tools via MCP protocol
- Agents discover and call these tools
- FastMCP framework simplifies server creation
- Tools are Python functions decorated with `@mcp.tool()`

**Use Case: Inventory Management**
- Server exposes inventory tracking functions
- Agents can query stock levels
- Agents can access sales data
- All through standard MCP interface

### Code Implementation

**File: [server.py](Labfiles/03d-use-local-mcp-server-tools/Python/server.py)**

```python
from mcp.server.fastmcp import FastMCP

# Create MCP server
mcp = FastMCP("Inventory")

# Tool 1: Get inventory levels
@mcp.tool()
def get_inventory_levels() -> dict:
    """Returns current inventory for all products."""
    return {
        "Moisturizer": 6,
        "Shampoo": 8,
        "Body Spray": 28,
        "Hair Gel": 5,
        "Lip Balm": 12,
        "Skin Serum": 9,
        "Cleanser": 30,
        "Conditioner": 3,
        "Setting Powder": 17,
        "Dry Shampoo": 45
    }

# Tool 2: Get weekly sales
@mcp.tool()
def get_weekly_sales() -> dict:
    """Returns number of units sold last week."""
    return {
        "Moisturizer": 22,
        "Shampoo": 18,
        "Body Spray": 3,
        "Hair Gel": 2,
        # ... more products
    }

# Start the server
mcp.run()
```

**How Agents Use It:**
1. Server runs on local/remote machine
2. Agent connects via MCP protocol
3. Agent discovers available tools (get_inventory_levels, get_weekly_sales)
4. Agent calls tools as needed based on instructions
5. Results returned to agent

**Key Concepts:**
- **FastMCP**: Framework for rapid MCP server development
- **@mcp.tool()**: Decorator to expose function as MCP tool
- **Docstring**: Describes what the tool does
- **Return values**: Automatically serialized to JSON
- **Tool discovery**: Agents automatically discover available functions

---

## Project 04: Agent Framework

### Location
`Labfiles/04-agent-framework/python/`

### Theory
**Agent Framework** is a higher-level SDK for building agentic applications.

**Key Differences from AgentClient:**
- AgentClient: Lower-level, more control, explicit tool management
- Agent Framework: Higher-level abstractions, simpler API, async support
- Async/await: Non-blocking I/O for better performance
- ChatAgent: Specialized agent for conversation tasks

**Architecture:**
```
ChatAgent (high-level interface)
    ↓
    Uses registered tools
    ↓
    Sends messages asynchronously
    ↓
    Agent Framework SDK
    ↓
    Azure AI Foundry backend
```

### Code Implementation

**File: [agent-framework.py](Labfiles/04-agent-framework/python/agent-framework.py)**

```python
import asyncio
from agent_framework import ChatAgent
from agent_framework.azure import AzureAIAgentClient
from azure.identity.aio import AzureCliCredential
from pydantic import Field
from typing import Annotated

async def main():
    # Load data
    with open('data.txt', 'r') as file:
        data = file.read()
    
    # Get user input
    user_prompt = input("What would you like me to do with it?\n\n")
    
    # Process expenses data
    await process_expenses_data(user_prompt, data)

async def process_expenses_data(prompt, expenses_data):
    """Process expenses using an agent"""
    
    # Create async agent
    async with (
        AzureCliCredential() as credential,
        ChatAgent(
            chat_client=AzureAIAgentClient(async_credential=credential),
            name="expenses_agent",
            instructions="""You are an expense claim assistant.
                           When user submits expenses, format them
                           and send via the send_email tool.""",
            tools=send_email  # Pass tool function
        ) as agent
    ):
        try:
            # Run agent with messages
            prompt_messages = [f"{prompt}: {expenses_data}"]
            response = await agent.run(prompt_messages)
            print(f"Agent:\n{response}")
        except Exception as e:
            print(f"Error: {e}")

# Define tool function with type hints
def send_email(
    to: Annotated[str, Field(description="Who to send the email to")],
    subject: Annotated[str, Field(description="The subject of the email")],
    body: Annotated[str, Field(description="The text body of the email")]
):
    """Simulates sending an email"""
    print(f"\nTo: {to}")
    print(f"Subject: {subject}")
    print(f"Body: {body}\n")

if __name__ == "__main__":
    asyncio.run(main())
```

**Key Concepts:**
- **ChatAgent**: High-level agent interface
- **AzureAIAgentClient**: Async-aware client
- **async/await**: Non-blocking concurrent execution
- **Annotated**: Type hints with metadata for tools
- **Field**: Describes function parameters for agent understanding
- **context manager**: Automatic cleanup of resources

---

## Project 05: Agent Orchestration

### Location
`Labfiles/05-agent-orchestration/Python/`

### Theory
**Sequential Orchestration** chains multiple agents together in a pipeline.

**Pattern: Sequential Processing**

```
Customer Feedback
    ↓
┌──────────────────────────────────────┐
│  Summarizer Agent                    │
│  Input: Raw feedback text            │
│  Output: One-sentence summary        │
│  "App crashes during photo upload"   │
└──────────────────┬───────────────────┘
                   ↓
┌──────────────────────────────────────┐
│  Classifier Agent                    │
│  Input: Summary                      │
│  Output: Category (Positive/Negative/Feature) │
│  "Negative"                          │
└──────────────────┬───────────────────┘
                   ↓
┌──────────────────────────────────────┐
│  Action Agent                        │
│  Input: Summary + Classification     │
│  Output: Recommended action          │
│  "Escalate as high-priority bug"     │
└──────────────────────────────────────┘
```

**When to Use Sequential Orchestration:**
- Multi-step problem solving
- Progressive refinement needed
- Results from one step feed into next
- Linear workflow (not branching)

### Code Implementation

**File: [agents.py](Labfiles/05-agent-orchestration/Python/agents.py)**

```python
import asyncio
from typing import cast
from agent_framework import ChatMessage, Role, SequentialBuilder, WorkflowOutputEvent
from agent_framework.azure import AzureAIAgentClient
from azure.identity import AzureCliCredential

async def main():
    # Define agent instructions
    summarizer_instructions = """
    Summarize feedback in one short sentence. Keep it neutral and concise.
    Example: "App crashes during photo upload."
    """
    
    classifier_instructions = """
    Classify as: Positive, Negative, or Feature request.
    """
    
    action_instructions = """
    Suggest next action in one short sentence.
    Example: "Escalate as high-priority bug for mobile team."
    """
    
    # Create async client
    credential = AzureCliCredential()
    async with AzureAIAgentClient(async_credential=credential) as chat_client:
        
        # Create three agents
        summarizer = chat_client.create_agent(
            instructions=summarizer_instructions,
            name="summarizer"
        )
        
        classifier = chat_client.create_agent(
            instructions=classifier_instructions,
            name="classifier"
        )
        
        action = chat_client.create_agent(
            instructions=action_instructions,
            name="action"
        )
        
        # Define feedback to process
        feedback = """
        I use the dashboard daily and it works well. 
        But the bright screen hurts my eyes at night. 
        If you added dark mode, it would be more comfortable.
        """
        
        # Create sequential workflow
        workflow = SequentialBuilder().participants(
            [summarizer, classifier, action]
        ).build()
        
        # Run workflow and collect outputs
        outputs = []
        async for event in workflow.run_stream(f"Customer feedback: {feedback}"):
            if isinstance(event, WorkflowOutputEvent):
                outputs.append(event.data)
        
        # Display results
        if outputs:
            for i, msg in enumerate(outputs[-1], start=1):
                name = msg.author_name or ("assistant" if msg.role == Role.ASSISTANT else "user")
                print(f"[{name}] {msg.text}")

if __name__ == "__main__":
    asyncio.run(main())
```

**Key Concepts:**
- **SequentialBuilder**: Creates linear workflow of agents
- **participants()**: Agents to include in workflow
- **run_stream()**: Async generator of workflow events
- **WorkflowOutputEvent**: Signals completion of a step
- **Chaining**: Output of one agent becomes input to next

---

## Project 06: Remote Agents with A2A

### Location
`Labfiles/06-build-remote-agents-with-a2a/python/`

### Theory
**A2A (Agent-to-Agent)** communication allows agents to run on different servers and communicate remotely.

**Architecture:**

```
┌──────────────────────────────────────────────────────────┐
│  CLIENT APPLICATION                                      │
│  ┌────────────────────────────────────────────────────┐  │
│  │ client.py                                          │  │
│  │ → Sends HTTP requests to agents                    │  │
│  │ → Processes responses                              │  │
│  └────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────┘
                         │
                    HTTP/REST API
                         │
┌──────────────────────────────────────────────────────────┐
│  ROUTING AGENT SERVER (Remote)                           │
│  ┌────────────────────────────────────────────────────┐  │
│  │ routing_agent/server.py                            │  │
│  │ → Runs as HTTP service on port 5001                │  │
│  │ → Receives requests, runs agent, returns response  │  │
│  └────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────┘
                         │
                    HTTP/REST API
                         │
        ┌────────────────────────────────────┐
        │  TITLE AGENT (Remote)              │
        │  title_agent/server.py             │
        │  Port: 5002                        │
        └────────────────────────────────────┘
        
        ┌────────────────────────────────────┐
        │  OUTLINE AGENT (Remote)            │
        │  outline_agent/server.py           │
        │  Port: 5003                        │
        └────────────────────────────────────┘
```

**Benefits of A2A:**
- **Scalability**: Agents run independently on different servers
- **Modularity**: Each agent focuses on one task
- **Reusability**: Agents can be used by multiple clients
- **Resilience**: If one agent fails, others continue
- **Distributed computing**: Leverage multiple machines

### Code Implementation

**File: [client.py](Labfiles/06-build-remote-agents-with-a2a/python/client.py)**

```python
import os
import asyncio
import requests
from dotenv import load_dotenv

load_dotenv()

# Configuration
server = os.environ["SERVER_URL"]  # e.g., "localhost"
port = os.environ["ROUTING_AGENT_PORT"]  # e.g., "5001"

def send_prompt(prompt: str):
    """Send prompt to remote agent via HTTP"""
    
    # Build endpoint URL
    url = f"http://{server}:{port}/message"
    payload = {"message": prompt}
    
    try:
        # Send HTTP POST request
        response = requests.post(url, json=payload)
        
        if response.status_code == 200:
            return response.json().get("response", "No response")
        else:
            return f"Error {response.status_code}: {response.text}"
    except Exception as e:
        return f"Request failed: {e}"

async def main():
    """Interactive client loop"""
    print("Enter a prompt for the agent. Type 'quit' to exit.")
    
    while True:
        user_input = input("User: ")
        
        if user_input.lower() == "quit":
            print("Goodbye!")
            break
        
        # Get response from remote agent
        response = send_prompt(user_input)
        print(f"Agent: {response}")

if __name__ == "__main__":
    asyncio.run(main())
```

**Agent Server Structure (routing_agent/server.py example):**

```python
# Each agent runs as an HTTP service
# Receives messages, processes them, returns responses
# Can call other agents via HTTP

from flask import Flask, request, jsonify
from agent_framework import AgentClient

app = Flask(__name__)

@app.route('/message', methods=['POST'])
def process_message():
    """Endpoint to receive and process messages"""
    
    data = request.json
    user_message = data.get('message')
    
    # Run agent with message
    response = agent.process(user_message)
    
    return jsonify({"response": response})

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5001)
```

**Key Concepts:**
- **HTTP API**: Agents communicate via REST/HTTP
- **Distributed**: Each agent runs independently
- **Orchestration**: Routing agent coordinates other agents
- **Decoupling**: Agents don't need direct dependencies
- **Port configuration**: Each agent listens on different port

---

## Summary Comparison Table

| Project | Type | Key Technology | Use Case | Complexity |
|---------|------|-----------------|----------|-----------|
| 01 | Portal UI | File Upload, Code Interpreter | Learning basics | Beginner |
| 02 | Programmatic | Code Interpreter Tool | Data analysis | Intermediate |
| 03 | Programmatic | Custom Functions | Business logic | Intermediate |
| 03b | Programmatic | Connected Agents | Complex workflows | Advanced |
| 03c | Programmatic | MCP Protocol | External integrations | Advanced |
| 03d | Programmatic | Custom MCP Server | Custom tools | Advanced |
| 04 | Programmatic | Agent Framework | Modern async patterns | Intermediate |
| 05 | Programmatic | Sequential Orchestration | Pipeline workflows | Advanced |
| 06 | Distributed | Agent-to-Agent (A2A) | Scalable systems | Expert |

---

## Common Patterns and Best Practices

### 1. **Tool Design**
```python
# Good: Clear type hints and descriptions
def submit_ticket(
    email: Annotated[str, Field(description="User email address")],
    description: Annotated[str, Field(description="Issue description")]
) -> str:
    """Submits a support ticket"""
    # Implementation
    return json.dumps({"ticket_id": "123"})
```

### 2. **Error Handling**
```python
response = thread.send_message(prompt)
if response.status == "failed":
    print(f"Error: {response.error_message}")
    # Handle failure gracefully
```

### 3. **Async Patterns**
```python
async with AzureAIAgentClient(async_credential=credential) as client:
    agent = client.create_agent(...)
    response = await agent.run(prompts)
```

### 4. **Environment Configuration**
```python
# .env file
PROJECT_ENDPOINT=https://your-project.eastus.ai.azure.com
MODEL_DEPLOYMENT_NAME=gpt-4o
```

### 5. **Threading and Conversation Management**
```python
# Each thread maintains conversation context
thread = agent_client.create_thread(
    instructions="You are a helpful assistant",
    tools=[tool1, tool2],
    name="Support Agent"
)

# Send multiple messages in same thread
response1 = thread.send_message("First question")
response2 = thread.send_message("Follow-up question")  # Has context from first
```

---

## Learning Path Recommendations

**For Beginners:**
1. Start with Project 01 (Fundamentals) in the portal
2. Move to Project 02 (Code Interpreter)
3. Try Project 03 (Custom Functions)

**For Intermediate Users:**
1. Project 04 (Agent Framework)
2. Project 03c (MCP)
3. Project 05 (Orchestration)

**For Advanced Users:**
1. Project 03b (Multi-Agent Triage)
2. Project 03d (Custom MCP Server)
3. Project 06 (A2A Communication)

---

## Key Takeaways

1. **AI Agents** are autonomous systems that use LLMs for reasoning
2. **Tools** extend agent capabilities (Code Interpreter, Functions, MCP)
3. **Multi-Agent Systems** solve complex problems through specialization
4. **Orchestration** patterns coordinate multiple agents
5. **MCP Protocol** standardizes tool integration
6. **A2A Communication** enables distributed agent networks
7. **Async/Await** improves performance in I/O-heavy operations
8. **Type Hints** are critical for tool discovery and execution

---

This guide covers the complete spectrum of agentic AI development with Azure Foundry, from basic concepts to distributed systems.
