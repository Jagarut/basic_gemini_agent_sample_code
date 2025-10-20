import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Import function schemas that define the interface for available tools
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.run_python_file import schema_run_python_file
from functions.write_file import schema_write_file
from call_function import call_function


def main():
    """
    Runs a command-line AI coding assistant powered by Google's Gemini API.

    This script enables users to interact with an AI agent that can inspect, read,
    execute, and modify files in the current working directory. The agent uses
    function calling to perform actions safely and transparently.

    Key Capabilities:
      - List files and folders (`get_files_info`)
      - Read the contents of a file (`get_file_content`)
      - Execute a Python script (`run_python_file`)
      - Create or overwrite a file (`write_file`)

    The assistant operates strictly within the current working directory for security.
    All file paths used by the AI are interpreted as relative to this directory.

    How It Works:
      1. Loads the `GEMINI_API_KEY` from a `.env` file or environment variables.
      2. Accepts a natural language prompt as the first command-line argument.
      3. Optionally enables detailed output (e.g., token counts) with `--verbose`.
      4. Sends the prompt to the Gemini model (`gemini-2.0-flash-001`) along with:
           - A system instruction that defines the agent’s role and rules.
           - A set of allowed tool functions the model may invoke.
      5. Enters a loop (up to 20 iterations) to handle multi-step reasoning:
           - If the model requests a function call, the script executes it via `call_function`
             and appends the result back to the conversation history.
           - If the model returns a final text response, it prints the answer and exits.
      6. In verbose mode, displays token usage statistics after each model response.

    Example Usage:
        $ python assistant.py "What files are in the src/ folder?"
        $ python assistant.py "Run the tests and show me the output." --verbose

    Requirements:
        - A valid `GEMINI_API_KEY` must be present in `.env` or the environment.
        - The working directory should contain the project the user wants to interact with.

    Exit Behavior:
        - Exits with code 1 if the API key is missing or no prompt is provided.
        - Otherwise, exits cleanly after delivering the AI’s final response.

    Note:
        Function calls are actually executed (not just printed), thanks to the `call_function`
        helper, which bridges the AI’s requests to real file system operations.
    """

    # Load environment variables from a `.env` file (if it exists)
    load_dotenv()

    # Fetch the Gemini API key from environment variables
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print(
            "Error: GEMINI_API_KEY not found in environment variables.", file=sys.stderr
        )
        sys.exit(1)

    # Initialize the Google Generative AI client with the provided key
    client = genai.Client(api_key=api_key)

    # Define the agent's behavior and constraints via a system instruction
    system_prompt = """
    You are a helpful AI coding agent operating in the user's current working directory.

    Your job is to assist with understanding, running, and modifying the code project.
    Always start by exploring the file structure to understand the project layout.
    When asked to verify functionality, run both the main code and its tests.

    You have access to these tools:
      - List files and directories
      - Read file contents
      - Execute Python scripts
      - Write or update files

    All file paths you reference must be relative to the current working directory.
    Do not include absolute paths or assume knowledge beyond the project root.
    """

    # Ensure the user provided a prompt
    if len(sys.argv) < 2:
        print("Please provide a prompt as a command line argument.")
        sys.exit(1)

    # Check if the user enabled verbose output
    verbose_flag = len(sys.argv) == 3 and sys.argv[2] == "--verbose"

    # Extract the user's request
    user_prompt = sys.argv[1]

    # Initialize the conversation history with the user's message
    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]

    # Declare the set of functions the AI is allowed to call
    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info,
            schema_get_file_content,
            schema_run_python_file,
            schema_write_file,
        ]
    )

    # Configure the generation request with tools and system instructions
    config = types.GenerateContentConfig(
        tools=[available_functions], system_instruction=system_prompt.strip()
    )

    # Allow up to 20 turns of interaction (to support multi-step tasks)
    max_iters = 20
    for i in range(max_iters):
        try:
            # Send the current conversation to the Gemini model
            response = client.models.generate_content(
                model="gemini-2.0-flash-001",
                contents=messages,
                config=config,
            )
        except Exception as e:
            print(f"API error: {e}", file=sys.stderr)
            sys.exit(1)

        # If verbose mode is on, print token usage info
        if verbose_flag and response.usage_metadata:
            print(f"User prompt: {user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

        # Append the model's response to the conversation history
        if response.candidates:
            for candidate in response.candidates:
                if candidate and candidate.content:
                    messages.append(candidate.content)

        # Check if the model wants to call a function
        if response.function_calls:
            # Execute each requested function and add the result to the conversation
            for function_call_part in response.function_calls:
                result = call_function(function_call_part, verbose_flag)
                messages.append(result)
        else:
            # If no function calls are needed, print the final answer and exit
            print(response.text)
            return


if __name__ == "__main__":
    main()
