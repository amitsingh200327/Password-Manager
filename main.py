"""
main.py
-------
Entry point for the Password Manager (CLI).

This program provides a secure, encrypted password vault that stores
credentials for different services (e.g. GitHub, Gmail) in an
AES-encrypted file on disk. The master password is never stored —
it is used only at runtime to derive the encryption key.

Run it with:
    python main.py

Project structure:
    main.py         -> menu loop / program flow (this file)
    vault.py        -> read/write encrypted vault file on disk
    encryption.py   -> Fernet encryption, key derivation (PBKDF2)
    display.py      -> all terminal output / formatting
"""

import getpass

from vault import (
    vault_exists,
    create_vault,
    get_all_entries,
    add_entry,
    delete_entry,
)
from encryption import WrongPasswordError
from display import (
    print_banner,
    print_menu,
    print_entries,
    print_entry_detail,
    print_success,
    print_error,
    print_info,
    print_goodbye,
)


def unlock_vault() -> str | None:
    """
    Handle the vault unlock / first-time setup flow.

    If no vault exists yet, prompts the user to create one with a
    master password. Otherwise, asks for the existing master password
    and verifies it by attempting a decryption.

    Returns:
        The verified master password string on success, or None if the
        user enters a wrong password (so the program can exit cleanly).
    """
    if not vault_exists():
        print_info("No vault found. Creating a new vault.")
        print_info("Choose a strong master password — it cannot be recovered if lost!")

        while True:
            master = getpass.getpass("\n  Set master password: ")
            confirm = getpass.getpass("  Confirm master password: ")

            if not master:
                print_error("Master password cannot be empty.")
                continue
            if master != confirm:
                print_error("Passwords do not match. Try again.")
                continue

            create_vault(master)
            print_success("Vault created and locked with your master password.")
            return master
    else:
        # Vault already exists — verify the password by trying to decrypt
        master = getpass.getpass("\n  Enter master password: ")
        try:
            get_all_entries(master)   # will raise WrongPasswordError if wrong
            print_success("Vault unlocked successfully.")
            return master
        except WrongPasswordError:
            print_error("Wrong master password. Access denied.")
            return None


def flow_add(master: str) -> None:
    """Prompt user for credentials and add them to the vault."""
    print("\n  --- Add New Password ---")
    service = input("  Service name (e.g. GitHub): ").strip()
    username = input("  Username / Email          : ").strip()
    password = getpass.getpass("  Password                  : ")

    if not service or not username or not password:
        print_error("All fields are required.")
        return

    new_id = add_entry(master, service, username, password)
    print_success(f'Entry #{new_id} for "{service}" saved and encrypted.')


def flow_view(master: str) -> None:
    """Display all vault entries, then let user pick one to reveal."""
    entries = get_all_entries(master)
    print_entries(entries)

    if not entries:
        return

    choice = input("\n  Enter ID to reveal password (or press Enter to go back): ").strip()
    if not choice:
        return

    try:
        target_id = int(choice)
    except ValueError:
        print_error("Please enter a valid numeric ID.")
        return

    matched = [e for e in entries if e["id"] == target_id]
    if not matched:
        print_error(f"No entry found with ID {target_id}.")
        return

    print_entry_detail(matched[0])


def flow_delete(master: str) -> None:
    """Show all entries and let user delete one by ID."""
    entries = get_all_entries(master)
    print_entries(entries)

    if not entries:
        return

    choice = input("\n  Enter ID to delete (or press Enter to go back): ").strip()
    if not choice:
        return

    try:
        target_id = int(choice)
    except ValueError:
        print_error("Please enter a valid numeric ID.")
        return

    # Confirm before deleting
    confirm = input(f"  Are you sure you want to delete entry #{target_id}? (yes/no): ").strip().lower()
    if confirm != "yes":
        print_info("Delete cancelled.")
        return

    deleted = delete_entry(master, target_id)
    if deleted:
        print_success(f"Entry #{target_id} deleted successfully.")
    else:
        print_error(f"No entry found with ID {target_id}.")


def main() -> None:
    """Run the main application loop."""
    print_banner()

    master = unlock_vault()
    if master is None:
        return   # Wrong password — exit gracefully

    while True:
        print_menu()
        choice = input("  Choose an option (1-4): ").strip()

        if choice == "1":
            flow_add(master)
        elif choice == "2":
            flow_view(master)
        elif choice == "3":
            flow_delete(master)
        elif choice == "4":
            print_goodbye()
            break
        else:
            print_error("Invalid option. Please enter 1 to 4.")


if __name__ == "__main__":
    main()
