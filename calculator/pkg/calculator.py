# calculator.py


class Calculator:
    """A simple infix expression evaluator supporting +, -, *, and /.

    This calculator evaluates space-separated arithmetic expressions in infix notation
    (e.g., "3 + 4 * 2") using a stack-based algorithm that respects operator precedence.
    It does NOT support parentheses, unary operators, or implicit multiplication.

    Examples:
        >>> calc = Calculator()
        >>> calc.evaluate("3 + 4 * 2")
        11.0
        >>> calc.evaluate("10 / 2 - 1")
        4.0
        >>> calc.evaluate("")
        None
    """

    def __init__(self):
        """Initialize the calculator with supported operators and their precedence."""
        # Map each operator symbol to its corresponding binary operation.
        self.operators = {
            "+": lambda a, b: a + b,
            "-": lambda a, b: a - b,
            "*": lambda a, b: a * b,
            "/": lambda a, b: a / b
            if b != 0
            else float("inf"),  # Avoid ZeroDivisionError
        }

        # Define precedence levels: higher number = higher precedence.
        self.precedence = {
            "+": 1,
            "-": 1,
            "*": 2,
            "/": 2,
        }

    def evaluate(self, expression):
        """Evaluate a space-separated infix arithmetic expression.

        Args:
            expression (str): The arithmetic expression to evaluate (e.g., "2 + 3 * 4").

        Returns:
            float or None: The result of the evaluation, or None if the input is empty
            or contains only whitespace.

        Raises:
            ValueError: If the expression contains invalid tokens or is malformed.
        """
        # Return None for empty or whitespace-only input.
        if not expression or expression.isspace():
            return None

        # Tokenize by splitting on whitespace (requires spaces between tokens!).
        tokens = expression.strip().split()

        # Delegate to the internal infix evaluator.
        return self._evaluate_infix(tokens)

    def _evaluate_infix(self, tokens):
        """Evaluate a list of tokens representing an infix expression using two stacks.

        This method implements a simplified version of the shunting-yard algorithm.
        It uses two stacks: one for operands (values) and one for operators.

        Args:
            tokens (List[str]): List of tokens (numbers and operators).

        Returns:
            float: The result of the evaluated expression.

        Raises:
            ValueError: If the expression is syntactically invalid.
        """
        values = []  # Stack for numeric operands
        operators = []  # Stack for pending operators

        for token in tokens:
            if token in self.operators:
                # Before pushing the current operator, apply any operators on the stack
                # that have equal or higher precedence (to respect order of operations).
                while (
                    operators
                    and operators[-1] in self.operators
                    and self.precedence[operators[-1]] >= self.precedence[token]
                ):
                    self._apply_operator(operators, values)
                # Push the current operator onto the stack.
                operators.append(token)
            else:
                # Attempt to parse the token as a number.
                try:
                    values.append(float(token))
                except ValueError:
                    raise ValueError(f"invalid token: {token}")

        # After processing all tokens, apply any remaining operators.
        while operators:
            self._apply_operator(operators, values)

        # A valid expression should result in exactly one value.
        if len(values) != 1:
            raise ValueError("invalid expression")

        return values[0]

    def _apply_operator(self, operators, values):
        """Pop an operator and two operands, apply the operation, and push the result.

        Operands are popped in reverse order to maintain left-to-right evaluation:
        the first popped is the right operand (b), the second is the left (a).

        Args:
            operators (List[str]): Stack of operators.
            values (List[float]): Stack of numeric values.

        Raises:
            ValueError: If there are fewer than two operands for a binary operator.
        """
        if not operators:
            return  # Nothing to apply

        operator = operators.pop()

        # Ensure there are at least two operands for a binary operation.
        if len(values) < 2:
            raise ValueError(f"not enough operands for operator {operator}")

        # Pop operands in reverse order: b then a (since stack is LIFO).
        b = values.pop()
        a = values.pop()

        # Apply the operator and push the result back onto the values stack.
        result = self.operators[operator](a, b)
        values.append(result)
