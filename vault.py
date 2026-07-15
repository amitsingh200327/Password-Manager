"""
vault.py
---------
Manages reading from and writing to the encrypted vault file on disk.

Vault file format (vault.dat):
    The file is a binary file with the following layout:
        [16 bytes] — random salt (plaintext, not secret)
        [rest]     — Fernet-encrypted JSON payload

    The JSON payload (when decrypted) looks like:
        [
            {
                "id": 1,
                "service": "GitHub",
                "username": "vimal123",
                "password": "mySecret!",
                "created_at": "2026-06-19 12:00:00"
            },
            ...
        ]

    The master password is NEVER stored — it is only used to derive
    the Fernet key at runtime.
"""

import json
import os
from datetime import datetime

from encryption import derive_key, encrypt_data, decrypt_data, generate_salt, WrongPasswordError

# Where the vault is stored relative to the src/ directory
VAULT_PATH = os.path.join(os.path.dirname(__file__), "..", "vault.dat")
SALT_SIZE = 16  # bytes


def vault_exists() -> bool:
    """Return True if a vault file already exists on disk."""
    return os.path.isfile(VAULT_PATH)


def create_vault(master_password: str) -> None:
    """
    Initialise a new, empty vault with the given master password.

    Generates a fresh salt, derives an encryption key, encrypts an
    empty list, and writes salt + ciphertext to disk.

    Args:
        master_password: The master password chosen by the user.
    """
    salt = generate_salt()
    key = derive_key(master_password, salt)
    ciphertext = encrypt_data(json.dumps([]), key)

    with open(VAULT_PATH, "wb") as f:
        f.write(salt + ciphertext)


def _load_entries(master_password: str) -> tuple[list, bytes]:
    """
    Internal helper: read the vault file and decrypt its contents.

    Args:
        master_password: The master password to decrypt with.

    Returns:
        A tuple of (entries_list, salt_bytes).

    Raises:
        WrongPasswordError: If decryption fails (wrong password).
    """
    with open(VAULT_PATH, "rb") as f:
        raw = f.read()

    salt = raw[:SALT_SIZE]
    ciphertext = raw[SALT_SIZE:]
    key = derive_key(master_password, salt)

    plaintext = decrypt_data(ciphertext, key)
    entries = json.loads(plaintext)
    return entries, salt


def _save_entries(entries: list, master_password: str, salt: bytes) -> None:
    """
    Internal helper: encrypt and write entries back to disk.

    Args:
        entries:         The list of password entry dicts.
        master_password: Master password to re-encrypt with.
        salt:            The original salt (reused — never rotated mid-session).
    """
    key = derive_key(master_password, salt)
    ciphertext = encrypt_data(json.dumps(entries), key)

    with open(VAULT_PATH, "wb") as f:
        f.write(salt + ciphertext)


def get_all_entries(master_password: str) -> list:
    """
    Return all password entries from the vault.

    Args:
        master_password: Master password for decryption.

    Returns:
        List of entry dicts, each with id, service, username, password, created_at.
    """
    entries, _ = _load_entries(master_password)
    return entries


def add_entry(master_password: str, service: str, username: str, password: str) -> int:
    """
    Add a new password entry to the vault.

    Args:
        master_password: Master password for decryption/re-encryption.
        service:         Name of the service (e.g. "GitHub").
        username:        Username or email for that service.
        password:        The password to store.

    Returns:
        The auto-assigned integer ID of the new entry.
    """
    entries, salt = _load_entries(master_password)

    # Auto-increment ID: max existing ID + 1, or 1 if vault is empty
    new_id = max((e["id"] for e in entries), default=0) + 1

    entries.append({
        "id": new_id,
        "service": service,
        "username": username,
        "password": password,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    })

    _save_entries(entries, master_password, salt)
    return new_id


def delete_entry(master_password: str, entry_id: int) -> bool:
    """
    Delete a password entry by its ID.

    Args:
        master_password: Master password for decryption/re-encryption.
        entry_id:        The integer ID of the entry to delete.

    Returns:
        True if the entry was found and deleted, False if ID not found.
    """
    entries, salt = _load_entries(master_password)
    original_count = len(entries)
    entries = [e for e in entries if e["id"] != entry_id]

    if len(entries) == original_count:
        return False  # nothing was removed

    _save_entries(entries, master_password, salt)
    return True
