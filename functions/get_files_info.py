import os
from google.genai import types


def get_files_info(working_directory, directory=None):
    """
    Lists the contents (files and subdirectories) of a specified directory relative to a given working directory.

    This function ensures that the requested directory is within the provided working directory to prevent
    directory traversal outside the allowed scope. For each item in the directory, it reports the name,
    file size in bytes (0 for directories), and whether it is a directory.

    Parameters
    ----------
    working_directory : str
        The absolute or relative path to the base (allowed) working directory. All operations are sandboxed
        within this directory.
    directory : str, optional
        A relative path from the working_directory to the target directory to inspect.
        If None or not provided, the function lists the contents of the working_directory itself.

    Returns
    -------
    str
        A formatted string listing each item in the target directory with its size and type (file vs. directory).
        If the requested directory is outside the working_directory, returns an error message string.

    Example
    -------
    >>> get_files_info("/home/user/project", "data")
    "- file1.txt: file_size=1024 bytes, is_dir=False \n- subdir: file_size=0 bytes, is_dir=True \n"
    """
    # Convert the working directory to an absolute path to establish a secure base
    abs_working_dir = os.path.abspath(working_directory)

    # Default to current directory if none is specified
    if directory is None:
        directory = "."

    # Resolve the absolute path of the target directory relative to the working directory
    abs_directory = os.path.abspath(os.path.join(working_directory, directory))

    # Security check: ensure the target directory is within the allowed working directory
    if (
        not abs_directory.startswith(abs_working_dir + os.sep)
        and abs_directory != abs_working_dir
    ):
        return f"Error: '{directory}' is not in the working directory"

    # List all items (files and folders) in the resolved directory
    contents = os.listdir(abs_directory)

    # Build the response string by iterating over each item
    final_response = ""
    for content in contents:
        content_path = os.path.join(abs_directory, content)
        is_dir = os.path.isdir(content_path)
        # os.path.getsize() returns 0 for directories; that's acceptable for this use case
        size = os.path.getsize(content_path)

        final_response += f"- {content}: file_size={size} bytes, is_dir={is_dir} \n"

    return final_response


# Define a function declaration schema for integration with Google Generative AI function calling
schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
        # Note: 'directory' is optional in the function logic, but JSON Schema doesn't enforce optionality here.
        # In practice, the AI may omit it, and the function handles None correctly.
    ),
)
