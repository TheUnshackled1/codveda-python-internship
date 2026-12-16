"""Level 1 - Task 1: Simple Calculator.

Performs basic arithmetic operations (+, -, *, /) using modular functions,
a dispatch table (DRY), input validation, and ZeroDivisionError handling.
"""

from typing import Callable


def add(a: float, b: float) -> float:
    """Return the sum of a and b."""
    return a + b


def subtract(a: float, b: float) -> float:
    """Return the difference of a and b."""
    return a - b


def multiply(a: float, b: float) -> float:
    """Return the product of a and b."""
    return a * b


def divide(a: float, b: float) -> float:
    """Return the quotient of a and b, raising ZeroDivisionError if b is 0."""
    if b == 0:
        raise ZeroDivisionError("Error: Cannot divide by zero.")
    return a / b


OPERATIONS: dict[str, tuple[str, str, Callable[[float, float], float]]] = {
    "1": ("Addition", "+", add),
    "2": ("Subtraction", "-", subtract),
    "3": ("Multiplication", "*", multiply),
    "4": ("Division", "/", divide),
}


def get_number(prompt: str) -> float:
    """Prompt the user until a valid number is entered."""
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("Invalid input. Please enter a valid number.")


def get_operation() -> tuple[str, Callable[[float, float], float]]:
    """Display available operations and return the selected (symbol, function)."""
    print("\nSelect an operation:")
    for key, (label, symbol, _) in OPERATIONS.items():
        print(f"  {key}. {label} ({symbol})")

    while True:
        choice = input("Enter choice (1-4): ").strip()
        if choice in OPERATIONS:
            _, symbol, func = OPERATIONS[choice]
            return symbol, func
        print("Invalid choice. Please select 1, 2, 3, or 4.")


def main() -> None:
    """Run the interactive calculator loop."""
    print("=== Simple Calculator ===")

    while True:
        num1 = get_number("\nEnter first number: ")
        num2 = get_number("Enter second number: ")
        symbol, operation = get_operation()

        try:
            result = operation(num1, num2)
            print(f"\nResult: {num1} {symbol} {num2} = {result}")
        except ZeroDivisionError as err:
            print(f"\n{err}")

        again = input("\nPerform another calculation? (y/n): ").strip().lower()
        if again != "y":
            print("Goodbye!")
            break


if __name__ == "__main__":
    main()
