"""
display.py
----------
All terminal output and formatting for the Password Manager CLI.
Keeping display logic here means the rest of the code never calls
print() directly, making it easy to redesign the UI in one place.
"""

BOX_WIDTH = 54


def print_banner() -> None:
    """Print the application startup banner."""
    print("=" * BOX_WIDTH)
    print("🔐  PASSWORD MANAGER (CLI)".center(BOX_WIDTH))
    print("Secured with Fernet Encryption (AES-128-CBC)".center(BOX_WIDTH))
    print("=" * BOX_WIDTH)


def print_menu() -> None:
    """Print the main menu."""
    print("\nMENU")
    print("  1. Add a new password")
    print("  2. View all passwords")
    print("  3. Delete a password")
    print("  4. Exit")


def print_entries(entries: list) -> None:
    """
    Print all vault entries in a formatted table.

    Args:
        entries: List of entry dicts from vault.get_all_entries().
    """
    if not entries:
        print("\n  [INFO] Your vault is empty. Add a password first.")
        return

    print("\n" + "-" * BOX_WIDTH)
    print(f"  {'ID':<5} {'SERVICE':<16} {'USERNAME':<18} {'SAVED ON'}")
    print("-" * BOX_WIDTH)
    for e in entries:
        print(f"  {e['id']:<5} {e['service']:<16} {e['username']:<18} {e['created_at'][:10]}")
    print("-" * BOX_WIDTH)
    print(f"  Total entries: {len(entries)}")


def print_entry_detail(entry: dict) -> None:
    """
    Print a single entry with the password revealed.

    Args:
        entry: A single entry dict.
    """
    print("\n" + "-" * BOX_WIDTH)
    print(f"  ID        : {entry['id']}")
    print(f"  Service   : {entry['service']}")
    print(f"  Username  : {entry['username']}")
    print(f"  Password  : {entry['password']}")
    print(f"  Saved on  : {entry['created_at']}")
    print("-" * BOX_WIDTH)


def print_success(message: str) -> None:
    """Print a success message."""
    print(f"\n  [✓] {message}")


def print_error(message: str) -> None:
    """Print an error message."""
    print(f"\n  [✗] {message}")


def print_info(message: str) -> None:
    """Print an informational message."""
    print(f"\n  [i] {message}")


def print_goodbye() -> None:
    """Print exit message."""
    print("\nVault locked. Goodbye! 🔒")
