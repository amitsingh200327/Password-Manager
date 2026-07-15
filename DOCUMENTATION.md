# Password Manager (CLI) — Technical Documentation

## 1. Overview

Password Manager (CLI) is a terminal-based Python application that
securely stores service credentials (username + password) in a locally
encrypted binary vault file. It was built as a 4-week internship
project (Intern ID: `CITS6383`) to demonstrate practical application of
symmetric encryption, key derivation, and safe credential handling.

## 2. Security Design

### 2.1 Why Fernet?

Fernet (from Python's `cryptography` library) was chosen because it:
- Provides **authenticated encryption** — it detects both tampering
  AND decryption with a wrong key (via HMAC-SHA256 authentication)
- Uses **AES-128-CBC** under the hood, a well-audited standard
- Is hard to misuse — no raw IV/nonce management required by the caller

### 2.2 Key Derivation (PBKDF2)

The master password is NEVER stored anywhere. Instead:
1. A **16-byte random salt** is generated once when the vault is
   first created and stored at the start of `vault.dat`.
2. Every time the program runs, PBKDF2-HMAC-SHA256 is applied to
   `(master_password + salt)` with **480,000 iterations** to produce
   a 256-bit key. The iteration count follows NIST SP 800-132
   recommendations for 2024+.
3. That key is used to decrypt the vault. If the password is wrong,
   Fernet's authentication tag fails and `WrongPasswordError` is raised.

### 2.3 Vault File Format

`vault.dat` is a plain binary file:

```
[Bytes 0–15 ]  Random salt (16 bytes, plaintext — not secret)
[Bytes 16+  ]  Fernet ciphertext of the JSON payload
```

The JSON payload (when decrypted) is a list of entry objects:
```json
[
  {
    "id": 1,
    "service": "GitHub",
    "username": "vimal123",
    "password": "gh_S3cur3Pass!",
    "created_at": "2026-06-19 12:00:00"
  }
]
```

## 3. Architecture

| Module          | Responsibility                                              |
|-----------------|-------------------------------------------------------------|
| `main.py`       | Menu loop, user input, wiring modules together              |
| `vault.py`      | Reading/writing `vault.dat`; entry CRUD operations          |
| `encryption.py` | Salt generation, PBKDF2 key derivation, Fernet encrypt/decrypt |
| `display.py`    | All `print()`-based terminal formatting                     |

## 4. Data Flow

**First run (vault creation):**
1. `vault_exists()` returns False → prompt user to set a master password
2. `generate_salt()` creates 16 random bytes
3. `derive_key(master_password, salt)` produces a Fernet key
4. `encrypt_data("[]", key)` encrypts an empty list
5. `salt + ciphertext` is written to `vault.dat`

**Subsequent runs:**
1. User enters master password
2. First 16 bytes of `vault.dat` are read as the salt
3. `derive_key(master_password, salt)` re-derives the key
4. `decrypt_data(ciphertext, key)` either succeeds (correct password)
   or raises `WrongPasswordError` (wrong password / tampered file)

**Add entry:**
1. Decrypt vault → get current list
2. Append new entry dict with auto-incremented ID and timestamp
3. Re-encrypt full list → write back to `vault.dat`

**Delete entry:**
1. Decrypt vault → filter out the entry with the matching ID
2. Re-encrypt → write back

## 5. Input Safety

- Passwords are always collected via `getpass.getpass()`, which
  suppresses terminal echo — the password never appears on screen
- Empty service name, username, or password are rejected before any
  disk write
- Delete requires explicit `yes` confirmation to prevent accidents

## 6. Limitations & Future Improvements

- No password strength checker on input (could add `zxcvbn` library)
- No master password change feature (would require re-encrypting vault
  with a new key derived from the new password)
- No search/filter — with many entries, a search-by-service feature
  would improve UX
- Single vault file — a multi-vault or multi-user design would need
  a different file-naming scheme
- No clipboard integration — could add `pyperclip` to copy passwords
  to clipboard without displaying them

## 7. References

- Python `cryptography` library: https://cryptography.io/en/latest/
- Fernet spec: https://github.com/fernet/spec/
- NIST SP 800-132 (PBKDF recommendations): https://csrc.nist.gov/publications/detail/sp/800-132/final
