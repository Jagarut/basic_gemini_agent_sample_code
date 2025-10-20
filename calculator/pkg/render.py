# render.py

import json


def format_json_output(expression: str, result: float, indent: int = 2) -> str:
    """
    Formats an expression and its evaluated result into a human-readable JSON string.

    This function ensures that if the result is a whole number (e.g., 42.0), it is
    serialized as an integer (42) in the JSON output for cleaner and more intuitive
    representation. Non-integer floats (e.g., 3.14) are left unchanged.

    Parameters
    ----------
    expression : str
        The original mathematical or computational expression as a string.
    result : float
        The numeric result of evaluating the expression. May be a whole number
        represented as a float (e.g., 10.0).
    indent : int, optional
        The number of spaces to use for JSON indentation (default is 2).

    Returns
    -------
    str
        A JSON-formatted string containing the expression and its result,
        with whole-number floats converted to integers in the output.

    Examples
    --------
    >>> format_json_output("2 + 3", 5.0)
    '{\\n  "expression": "2 + 3",\\n  "result": 5\\n}'

    >>> format_json_output("1.5 * 2", 3.0)
    '{\\n  "expression": "1.5 * 2",\\n  "result": 3\\n}'

    >>> format_json_output("pi", 3.14159)
    '{\\n  "expression": "pi",\\n  "result": 3.14159\\n}'
    """
    # Convert float results that represent whole numbers (e.g., 7.0) to int
    # so they appear without a decimal point in the JSON output (e.g., 7 instead of 7.0).
    # This improves readability and matches user expectations for integer results.
    if isinstance(result, float) and result.is_integer():
        result_to_dump = int(result)
    else:
        result_to_dump = result

    output_data = {
        "expression": expression,
        "result": result_to_dump,
    }
    return json.dumps(output_data, indent=indent)
