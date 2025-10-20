from google.genai import types

# Import custom tool functions
from functions.get_files_info import get_files_info
from functions.get_file_content import get_file_content
from functions.run_python_file import run_python_file
from functions.write_file import write_file

# Define the working directory used by all tool functions
working_directory = "calculator"


def call_function(function_call_part, verbose=False):
    """
    Dispatches a function call based on the provided function name and arguments,
    executes the corresponding tool function in the context of the working directory,
    and returns a structured response compatible with Google's Generative AI (GenAI) API.

    This function acts as a router for tool calls made by an AI agent. It supports
    four operations:
        - get_files_info: Lists files and metadata in the working directory.
        - get_file_content: Reads the content of a specified file.
        - run_python_file: Executes a Python script and returns its output.
        - write_file: Writes content to a file.

    Parameters:
        function_call_part (types.FunctionCall): An object containing:
            - .name: the name of the function to call (as a string).
            - .args: a dictionary of keyword arguments for the function.
        verbose (bool): If True, prints detailed function call info; otherwise, prints minimal info.

    Returns:
        types.Content: A structured message part representing the tool's response.
            - On success: includes the result under the "result" key.
            - On unknown function: includes an error message.
    """
    # Log the function call based on verbosity setting
    if verbose:
        print(f"Calling function: {function_call_part.name}({function_call_part.args})")
    else:
        print(f" - Calling function: {function_call_part.name}")

    result = ""

    # Route the call to the appropriate tool function
    if function_call_part.name == "get_files_info":
        result = get_files_info(working_directory, **function_call_part.args)
    elif function_call_part.name == "get_file_content":
        result = get_file_content(working_directory, **function_call_part.args)
    elif function_call_part.name == "run_python_file":
        result = run_python_file(working_directory, **function_call_part.args)
    elif function_call_part.name == "write_file":
        result = write_file(working_directory, **function_call_part.args)
    else:
        # Handle unknown function names
        result = ""

    # If no result was produced (e.g., unknown function), return an error response
    if result == "":
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_call_part.name,
                    response={"error": f"Unknown function: {function_call_part.name}"},
                )
            ],
        )

    # Return a successful tool response
    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_call_part.name,
                response={"result": result},
            )
        ],
    )
