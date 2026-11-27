"""Terminal UI input helpers with validation."""

from validation.validators import ValidationError


def prompt(prompt_text: str) -> str:
    return input(prompt_text).strip()


def prompt_int(prompt_text: str) -> int:
    while True:
        try:
            return int(prompt(prompt_text))
        except ValueError:
            print("Error: please enter a valid whole number.")


def prompt_float(prompt_text: str) -> float:
    while True:
        try:
            return float(prompt(prompt_text))
        except ValueError:
            print("Error: please enter a valid number.")


def prompt_non_empty(prompt_text: str) -> str:
    while True:
        value = prompt(prompt_text)
        if value:
            return value
        print("Error: this field is required.")


def prompt_choice(options: dict, prompt_text: str = "Select an option: ") -> str:
    """options: dict of label -> value. Returns selected value."""
    for key, label in options.items():
        print(f"  {key}. {label}")
    while True:
        choice = prompt(prompt_text).strip()
        if choice in options:
            return options[choice]
        print("Error: invalid option, try again.")


def confirm(prompt_text: str) -> bool:
    while True:
        answer = prompt(f"{prompt_text} (y/n): ").lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("Error: please enter y or n.")


def press_enter():
    input("\nPress Enter to continue...")


def header(title: str):
    print("\n" + "=" * 60)
    print(title.center(60))
    print("=" * 60)
