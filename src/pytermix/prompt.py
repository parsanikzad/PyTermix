"""Small input helpers for command-line applications."""
from __future__ import annotations

def prompt(message: str, *, default: str | None = None,
           required: bool = False) -> str:
    """Ask for a text value, optionally providing a default."""
    suffix = f" [{default}]" if default is not None else ""
    while True:
        value = input(f"{message}{suffix}: ").strip()
        if not value and default is not None: return default
        if value or not required: return value
        print("This field is required.")

def confirm(message: str, *, default: bool = False) -> bool:
    """Ask a yes/no question."""
    hint = "Y/n" if default else "y/N"
    while True:
        value = input(f"{message} [{hint}]: ").strip().lower()
        if not value: return default
        if value in {"y", "yes"}: return True
        if value in {"n", "no"}: return False
        print("Please answer yes or no.")

def select(message: str, choices: list[str] | tuple[str, ...]) -> str:
    """Display numbered choices and return the selected value."""
    if not choices: raise ValueError("choices cannot be empty")
    for index, choice in enumerate(choices, start=1): print(f"  {index}. {choice}")
    while True:
        raw = input(f"{message} (1-{len(choices)}): ").strip()
        try: index = int(raw)
        except ValueError:
            print("Enter a number."); continue
        if 1 <= index <= len(choices): return choices[index - 1]
        print(f"Choose a number between 1 and {len(choices)}.")
