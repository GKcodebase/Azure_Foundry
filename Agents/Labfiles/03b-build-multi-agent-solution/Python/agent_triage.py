import os
from dotenv import load_dotenv

# Add references
from agent_framework import AgentsClient, Role, SequentialBuilder, WorkflowOutputEvent
from agent_framework.azure import AzureAIAgentClient
from azure.identity import AzureCliCredential



# Clear the console
os.system('cls' if os.name=='nt' else 'clear')

# Load environment variables from .env file
load_dotenv()
project_endpoint = os.getenv("PROJECT_ENDPOINT")
model_deployment = os.getenv("MODEL_DEPLOYMENT_NAME")


# Connect to the agents client
credential = AzureCliCredential()
agents_client = AgentsClient(
    endpoint=project_endpoint,
    async_credential=credential,
)

with agents_client:


    # Create an agent to prioritize support tickets
    priority_agent = agents_client.create_agent(
        model=model_deployment,
        name="priority-agent",
        instructions="You are a support ticket prioritizer. When a user submits a support ticket, you analyze the description and assign a priority level (High, Medium, Low).",
    )

    # Create an agent to assign tickets to the appropriate team
    assign_agent = agents_client.create_agent(
        model=model_deployment,
        name="assign-agent",
        instructions="You are a support ticket assigner. When a user submits a support ticket, you analyze the description and assign it to the appropriate team.",
    )

    # Create an agent to estimate effort for a support ticket
    effort_agent = agents_client.create_agent(
        model=model_deployment,
        name="effort-agent",
        instructions="You are a support ticket effort estimator. When a user submits a support ticket, you analyze the description and estimate the effort required to resolve the issue (in hours).",
    )

    # Create connected agent tools for the support agents
    priority_tool = agents_client.create_connected_agent_tool(
        agent=priority_agent,
        name="Priority Agent Tool",
        description="A tool to prioritize support tickets.",
    )

    assign_tool = agents_client.create_connected_agent_tool(
        agent=assign_agent,
        name="Assign Agent Tool",
        description="A tool to assign support tickets.",
    )

    effort_tool = agents_client.create_connected_agent_tool(
        agent=effort_agent,
        name="Effort Agent Tool",
        description="A tool to estimate effort for support tickets.",
    )

    # Create an agent to triage support ticket processing by using connected agents
    triage_agent = agents_client.create_agent(
        model=model_deployment,
        name="triage-agent",
        instructions="You are a support ticket triage agent. When a user submits a support ticket, you use the priority, assign, and effort tools to process the ticket.",
    )

    # Use the agents to triage a support issue
    triage_thread = agents_client.threads.create_agent_thread(
        agent=triage_agent,
        tools=[priority_tool, assign_tool, effort_tool],
        name="Support Ticket Triage Thread",
    )
    print(f"You're chatting with: {triage_agent.name} ({triage_agent.id})")
    # Clean up
    triage_thread.delete()
    priority_tool.delete()
    assign_tool.delete()
    effort_tool.delete()
    agents_client.delete_agent(triage_agent.id)
    agents_client.delete_agent(priority_agent.id)
    agents_client.delete_agent(assign_agent.id)
    agents_client.delete_agent(effort_agent.id)    

