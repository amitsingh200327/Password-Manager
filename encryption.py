"""
encryption.py
--------------
Handles all cryptographic operations for the Password Manager.

Uses Fernet symmetric encryption from the `cryptography` library.
Fernet guarantees that a message encrypted using it cannot be
manipulated or read without the key — making it ideal for a
password vault.

Key derivation:
    The user's master password is NEVER stored anywhere. Instead, it is
    passed through PBKDF2-HMAC-SHA256 (a standard key-derivation
    function) with a random salt to produce a Fernet-compatible
    256-bit key. The salt IS stored (in plain text inside the vault
    file) because it is not secret — it just ensures that two users
    with the same master password get different encryption keys.
"""

import base64
import os
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

# Number of PBKDF2 iterations — higher = slower brute-force attacks
PBKDF2_ITERATIONS = 480_000


class WrongPasswordError(Exception):
    """Raised when the master password provided is incorrect."""
    pass


def generate_salt() -> bytes:
    """
    Generate a cryptographically secure random 16-byte salt.

    Returns:
        16 random bytes to be stored alongside the vault.
    """
    return os.urandom(16)


def derive_key(master_password: str, salt: bytes) -> bytes:
    """
    Derive a 256-bit Fernet key from the master password and salt.

    Uses PBKDF2-HMAC-SHA256, which is the industry-standard approach
    for turning a human-memorable password into a strong encryption key.

    Args:
        master_password: The plaintext master password entered by the user.
        salt: The random salt stored in the vault file.

    Returns:
        A URL-safe base64-encoded 32-byte key suitable for Fernet.
    """
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=PBKDF2_ITERATIONS,
    )
    key = base64.urlsafe_b64encode(kdf.derive(master_password.encode()))
    return key


def encrypt_data(data: str, key: bytes) -> bytes:
    """
    Encrypt a plaintext string using a Fernet key.

    Args:
        data: The plaintext string to encrypt (e.g. JSON vault contents).
        key:  The Fernet key produced by derive_key().

    Returns:
        Encrypted bytes that can be safely written to disk.
    """
    fernet = Fernet(key)
    return fernet.encrypt(data.encode())


def decrypt_data(token: bytes, key: bytes) -> str:
    """
    Decrypt a Fernet-encrypted token back to a plaintext string.

    Args:
        token: The encrypted bytes read from disk.
        key:   The Fernet key produced by derive_key().

    Returns:
        The original plaintext string.

    Raises:
        WrongPasswordError: If the key is wrong (wrong master password)
                            or the data has been tampered with.
    """
    fernet = Fernet(key)
    try:
        return fernet.decrypt(token).decode()
    except InvalidToken:
        raise WrongPasswordError(
            "Incorrect master password or the vault file has been corrupted."
        )
