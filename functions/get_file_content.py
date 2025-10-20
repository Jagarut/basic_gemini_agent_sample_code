import os
from config import MAX_CHARS
from google.genai import types


def get_file_content(working_directory: str, file_path: str) -> str:
    """
    Safely reads and returns the content of a file located within a specified working directory.

    This function ensures that:
      - The requested file resides within the given working directory (to prevent directory traversal).
      - The file actually exists and is a regular file.
      - Only up to `MAX_CHARS` characters are read to avoid memory issues with large files.
      - A clear error message is returned for any issues (e.g., security violation, missing file, read error).

    If the file exceeds `MAX_CHARS` in length, the content is truncated and a note is appended.

    Args:
        working_directory (str): The base directory from which relative file paths are resolved.
        file_path (str): The relative path to the target file from the working directory.

    Returns:
        str: The file content (possibly truncated), or an error message if something went wrong.
    """
    # Resolve absolute paths for both the working directory and the target file
    abs_working_dir = os.path.abspath(working_directory)
    abs_file_path = os.path.abspath(os.path.join(working_directory, file_path))

    # Security check: ensure the requested file is inside the working directory
    if (
        not abs_file_path.startswith(abs_working_dir + os.sep)
        and abs_file_path != abs_working_dir
    ):
        return f'Error: "{file_path}" is not in the working directory'

    # Verify that the target path points to an actual file
    if not os.path.isfile(abs_file_path):
        return f'Error: "{file_path}" is not a file'

    file_content_string = ""
    try:
        # Open and read the file, limited to MAX_CHARS to prevent excessive memory usage
        with open(abs_file_path, "r", encoding="utf-8") as f:
            file_content_string = f.read(MAX_CHARS)

            # If the file was longer than MAX_CHARS, indicate truncation
            if len(file_content_string) >= MAX_CHARS:
                file_content_string += (
                    f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
                )
        return file_content_string

    except Exception as e:
        # Return a generic but informative error if reading fails (e.g., encoding issues, permissions)
        return f"Exception reading file: {e}"


# Schema definition for use with Google Generative AI function calling
schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Gets the content of a given file as a string, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file from the working directory.",
            ),
        },
        required=["file_path"],  # Explicitly mark file_path as required
    ),
)
