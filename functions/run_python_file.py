import os
import subprocess
from google.genai import types


def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    """
    Executes a Python script within a specified working directory with safety checks.

    This function ensures that:
        - The target file resides inside the provided working directory (to prevent path traversal).
        - The target path points to an actual file.
        - The file has a `.py` extension.
    If all checks pass, it runs the script using the system's default `python` command,
    captures its standard output and error streams, and returns a formatted result.

    Parameters
    ----------
    working_directory : str
        The directory from which the Python script will be executed.
    file_path : str
        The relative path (from the working directory) to the Python script to run.
    args : list[str], optional
        Additional command-line arguments to pass to the script.
        Example: args=["--input", "data.txt"] → `python script.py --input data.txt`

    Returns
    -------
    str
        A human-readable string containing:
            - The script's stdout and stderr (if any),
            - An error message if execution fails or validation fails,
            - The process exit code if non-zero.
        Returns a success message even if the script produces no output.
    """
    # Convert working directory to absolute path for consistent comparison
    abs_working_dir = os.path.abspath(working_directory)
    # Resolve the absolute path of the target file, relative to the working directory
    abs_file_path = os.path.abspath(os.path.join(working_directory, file_path))

    # Security check: prevent accessing files outside the working directory
    if (
        not abs_file_path.startswith(abs_working_dir + os.sep)
        and abs_file_path != abs_working_dir
    ):
        return f'Error: "{file_path}" is not in the working directory'

    # Verify the target path exists and is a file
    if not os.path.isfile(abs_file_path):
        return f'Error: "{file_path}" is not a file'

    # Ensure the file is a Python script
    if not file_path.endswith(".py"):
        return f'Error: "{file_path}" is not a python file'

    try:
        # Execute the Python script in the specified working directory
        # Timeout after 30 seconds to avoid hanging processes
        final_args = ["python", file_path]

        if args is None:
            args = []

        final_args.extend(args)
        output = subprocess.run(
            final_args,  # Command: run 'python <file_path>'
            cwd=abs_working_dir,  # Set working directory
            timeout=30,  # Enforce 30-second execution limit
            capture_output=True,  # Capture stdout and stderr
            text=True,  # Return output as strings (not bytes)
        )

        # Format the output for readability
        final_string = f"""
        STDOUT: {output.stdout}
        STDERR: {output.stderr}
        """

        # Handle case where script produces no visible output
        if output.stdout.strip() == "" and output.stderr.strip() == "":
            final_string = "No output produced.\n"

        # Append exit code if the process failed
        if output.returncode != 0:
            final_string += f"Process exited with code {output.returncode}"

        return final_string

    except subprocess.TimeoutExpired:
        return "Error: executing python file – process timed out after 30 seconds"
    except Exception as e:
        return f"Error: executing python file {e}"


schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a python file with the python interpreter. Accepts additional CLI args as an optional array.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file to run relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="An optional array of strings to be used as the CLI args fot the Pythonfile.",
                items=types.Schema(
                    type=types.Type.STRING,
                ),
            ),
        },
    ),
)
