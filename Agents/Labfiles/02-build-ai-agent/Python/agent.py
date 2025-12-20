import os
from dotenv import load_dotenv
from typing import Any
from pathlib import Path


# Add references
from agent_framework import  Role, AgentClient, CodeInterpreterTool


def main(): 

    # Clear the console
    os.system('cls' if os.name=='nt' else 'clear')

    # Load environment variables from .env file
    load_dotenv()
    project_endpoint= os.getenv("PROJECT_ENDPOINT")
    model_deployment = os.getenv("MODEL_DEPLOYMENT_NAME")

    # Display the data to be analyzed
    script_dir = Path(__file__).parent  # Get the directory of the script
    file_path = script_dir / 'data.txt'

    with file_path.open('r') as file:
        data = file.read() + "\n"
        print(data)

    # Connect to the Agent client
    with AgentClient(
        endpoint=project_endpoint,
        deployment=model_deployment,
    ) as agent_client:


        # Upload the data file and create a CodeInterpreterTool
        code_tool = agent_client.create_tool(
            tool=CodeInterpreterTool(
                name="Code Interpreter",
                description="A tool to analyze customer feedback data in a text file.",
                file_paths=[file_path],
            )
        )


        # Define an agent that uses the CodeInterpreterTool
        agent_instructions = """
        You are an AI agent that analyzes customer feedback data in a text file using the Code Interpreter tool.
        Your task is to read the feedback data from the file and provide insights based on user prompts.
        Use the Code Interpreter tool to read and analyze the data as needed.
        """     

        # Create a thread for the conversation
        thread = agent_client.create_thread(
            instructions=agent_instructions,
            tools=[code_tool],
            name="Feedback Analysis Agent",
        )
    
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
