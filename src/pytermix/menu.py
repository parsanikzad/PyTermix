"""Numbered terminal menus."""
from __future__ import annotations
from collections.abc import Sequence

def menu(options: Sequence[str], *, title: str = "Menu",
         prompt_text: str = "Choose an option",
         exit_option: bool = False) -> str | None:
    """Show a numbered menu and return the chosen option."""
    if not options: raise ValueError("options cannot be empty")
    print(f"\n{title}")
    print("─" * len(title))
    for index, option in enumerate(options, start=1): print(f"  {index}. {option}")
    if exit_option: print("  0. Exit")
    while True:
        raw = input(f"{prompt_text}: ").strip()
        try: choice = int(raw)
        except ValueError:
            print("Enter a number."); continue
        if exit_option and choice == 0: return None
        if 1 <= choice <= len(options): return options[choice - 1]
        print(f"Choose a number between {'0' if exit_option else '1'} and {len(options)}.")
