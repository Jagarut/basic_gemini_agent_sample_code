import os
from google.genai import types


def write_file(working_directory, file_path, content):
    """Safely write content to a file within a restricted working directory.

    This function ensures that the target file path is contained within the specified
    working directory to prevent path traversal attacks (e.g., using '../' to escape).
    It automatically creates any missing parent directories and writes the given content
    to the file, overwriting it if it already exists.

    Args:
        working_directory (str): The base directory that acts as a sandbox.
                                 File writes are only allowed inside this directory.
        file_path (str): The relative (or potentially unsafe) path to the target file,
                         interpreted relative to `working_directory`.
        content (str): The string content to write into the file.

    Returns:
        str: A human-readable message indicating success or failure.
             On success: confirms the file written and character count.
             On error: describes the issue (e.g., path outside working dir, I/O error).

    Example:
        >>> msg = write_file("/safe/dir", "subdir/file.txt", "Hello")
        >>> print(msg)
        Successfully wrote to "subdir/file.txt" (5 characters written)
    """
    # Convert the working directory to an absolute, normalized path
    abs_working_dir = os.path.abspath(working_directory)

    # Resolve the full absolute path of the target file by joining and normalizing
    # This handles cases where `file_path` contains '..' or is absolute
    abs_file_path = os.path.abspath(os.path.join(working_directory, file_path))

    # Security check: ensure the resolved file path is inside the working directory
    # Prevents directory traversal attacks (e.g., writing to /etc/passwd)
    if not abs_file_path.startswith(abs_working_dir + os.sep):
        # Note: appending os.sep prevents partial matches (e.g., "/safe/dir2" matching "/safe/dir")
        return f'Error: "{file_path}" is not in the working directory'

    # Create parent directories if they don't exist
    # We do this regardless of whether the file exists, because:
    #   - If the file doesn't exist, we need the directory to create it.
    #   - If the file exists, its parent must already exist—but calling makedirs with
    #     exist_ok=True is safe and idempotent.
    parent_dir = os.path.dirname(abs_file_path)
    os.makedirs(parent_dir, exist_ok=True)

    # Attempt to write the content to the file
    try:
        with open(abs_file_path, "w") as f:
            f.write(content)
        return (
            f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
        )
    except Exception as e:
        return f"Failed to write to file: {file_path}, {e}"


schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Overwrites an existing file or write to a new file if it doesn't exist (and creates required parent dirs safely), constrained to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file to write.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content to write to the file as string.",
            ),
        },
    ),
)
