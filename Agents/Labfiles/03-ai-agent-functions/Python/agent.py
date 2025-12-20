import os
from dotenv import load_dotenv
from typing import Any
from pathlib import Path


# Add references
# Add references
from azure.identity import DefaultAzureCredential
from azure.ai.agents import AgentsClient
from azure.ai.agents.models import McpTool, ToolSet, ListSortOrder

def main(): 

    # Clear the console
    os.system('cls' if os.name=='nt' else 'clear')

    # Load environment variables from .env file
    load_dotenv()
    project_endpoint= os.getenv("PROJECT_ENDPOINT")
    model_deployment = os.getenv("MODEL_DEPLOYMENT_NAME")


    # Connect to the Agent client
    agent_client = AgentsClient(
        endpoint=project_endpoint,
        credential=DefaultAzureCredential
            (exclude_environment_credential=True,
            exclude_managed_identity_credential=True)
    )
        
    # Define an agent that can use the custom functions
    with agent_client:

        functions = FunctionTool(user_functions)
        toolset = ToolSet()
        toolset.add(functions)
        agent_client.enable_auto_function_calls(toolset)
                
        agent = agent_client.create_agent(
            model=model_deployment,
            name="support-agent",
            instructions="""You are a technical support agent.
                            When a user has a technical issue, you get their email address and a description of the issue.
                            Then you use those values to submit a support ticket using the function available to you.
                            If a file is saved, tell the user the file name.
                        """,
            toolset=toolset
        )

        thread = agent_client.threads.create()
        print(f"You're chatting with: {agent.name} ({agent.id})")
        
    
        # Loop until the user types 'quit'
        while True:
            # Get input text
            user_prompt = input("Enter a prompt (or type 'quit' to exit): ")
            if user_prompt.lower() == "quit":
                break
            if len(user_prompt) == 0:
                print("Please enter a prompt.")
                continue

            # Send a prompt to the agent
            response = thread.send_message(user_prompt)


            # Check the run status for failures
            if response.status == "failed":
                print(f"Error: {response.error_message}")
                continue
                
            # Show the latest response from the agent
            print("\nAgent Response:")
            print(response.choices[0].message.text)


        # Get the conversation history
        history = thread.get_messages()
        print("\nConversation History:")
        for msg in history:
            author = msg.author_name if msg.author_name else ("assistant" if msg.role == Role.ASSISTANT else "user")
            print(f"{author}: {msg.text}\n")


        # Clean up
        thread.delete()
        code_tool.delete()
        agent_client.delete_thread(thread.id)
        agent_client.delete_tool(code_tool.id)
    

if __name__ == '__main__': 
    main()
