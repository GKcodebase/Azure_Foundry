# Chat-App

Description
-
This small Chat-App is a command-line example that demonstrates how to connect to an Azure AI Foundry / Azure OpenAI style endpoint, send a prompt, and display a chat-style completion. The script uses environment variables for configuration and expects to run inside a Python virtual environment.

Code explanation
-
- `chat-app.py` — Main script. It:
	- Loads environment variables from a `.env` file (via `python-dotenv`).
	- Initializes the Project / OpenAI client(s) and reads the `PROJECT_ENDPOINT` and `MODEL_DEPLOYMENT` environment variables.
	- Presents a simple REPL loop where the user types prompts; the app sends them to the model and prints responses.
	- Note: the repository contains multiple edits of the sample script — some earlier versions import `azure.ai.projects` and call a `ProjectClient` helper, while others use the `openai` package directly. Ensure your `chat-app.py` variant matches the packages installed in your environment.

Required environment variables
-
- `PROJECT_ENDPOINT` — The Azure OpenAI / Foundry project endpoint or API base URL. Example: `https://<resource-name>.openai.azure.com` or your Foundry project URL.
- `MODEL_DEPLOYMENT` — The model deployment or model name to use for completions (e.g., `gpt-4o` or a specific deployment id in Azure).
- `OPENAI_API_KEY` — (If using the `openai` package) API key for Azure OpenAI. If your script uses Azure AD authentication (via `DefaultAzureCredential`), this may not be required.

Quick setup and run (recommended: use a virtualenv)
-
1. Open a terminal and change to the `Chat-App` directory:

```bash
cd MicrosoftFoundrySDK/Chat-App
```

2. Create a virtual environment and activate it (macOS / Linux):

```bash
python3 -m venv .venv
source .venv/bin/activate
```

On Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

3. Upgrade pip and install dependencies (the repository's requirements file may be named `requirement.txt`):

```bash
python -m pip install --upgrade pip
python -m pip install -r requirement.txt
```

4. Add configuration — create a `.env` file in the same folder (or export env vars). Example `.env`:

```dotenv
PROJECT_ENDPOINT=https://<your-resource>.openai.azure.com
MODEL_DEPLOYMENT=<your-deployment-name>
OPENAI_API_KEY=<your-azure-openai-key>
# If using Azure AD authentication via DefaultAzureCredential, set AZURE_CLIENT_ID, AZURE_TENANT_ID, and AZURE_CLIENT_SECRET as appropriate.
```

5. Run the chat app:

```bash
python chat-app.py
```

6. Use the interactive prompt. Type your message and press Enter to send. Type `quit` to exit.

Troubleshooting
-
- If you see import errors like `ModuleNotFoundError: No module named 'azure.ai.project'`, check which package you installed. The maintained package is `azure-ai-projects` which exposes `azure.ai.projects` and the exported client class is `AIProjectClient` (not `ProjectClient`).
- If the script complains about missing API keys, ensure `OPENAI_API_KEY` is set or use `DefaultAzureCredential` + proper Azure AD credentials.
- If you encounter an `urllib3` LibreSSL warning on macOS, it's informational — the HTTP stack still works but some features may require an OpenSSL-linked Python build. You can ignore this for local testing.

Further improvements
-
- Add explicit environment validation at startup and print helpful errors if required env vars are missing.
- Choose one SDK pattern and keep `chat-app.py` consistent: either use the Azure SDK (`azure-ai-projects` + `AIProjectClient`) or the `openai` package (configured for Azure). Mixing both can be confusing.

License / Attribution
-
This repository contains sample code; follow the included LICENSE file for usage terms.

