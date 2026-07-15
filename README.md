# 🔐 Password Manager (CLI)

A secure, terminal-based password manager that stores your credentials
in an **AES-encrypted vault file** on disk. No passwords are ever
stored in plain text — not even the master password.

---

## 📋 Internship Submission Details

| Field            | Value                                                              |
|------------------|--------------------------------------------------------------------|
| **Intern ID**    | CITS6383                                                            |
| **Full Name**    | Amit Singh                                             |
| **No. of Weeks** | 4 weeks                                                            |
| **Project Name** | Password Manager (Encryption)                                      |
| **Project Scope**| Build a CLI-based password manager in Python that stores service credentials in a Fernet-encrypted vault file, protected by a master password that is never stored. Supports add, view (with password reveal), and delete operations. |

---

## ✨ Features

- 🔑 **Master password** protects the vault — never stored anywhere
- 🔒 **Fernet encryption** (AES-128-CBC) for the vault file
- 🧂 **PBKDF2-HMAC-SHA256** key derivation with a random salt (480,000 iterations)
- ➕ **Add** credentials (service, username, password)
- 👁️ **View** all entries in a table; reveal a specific password by ID
- 🗑️ **Delete** an entry by ID with confirmation prompt
- ⚠️ **Wrong password detection** — access denied without crashing
- 🔐 Passwords hidden from terminal during input (`getpass`)

---

## 🛠️ Tech Stack

- **Language:** Python 3.9+
- **Library:** [`cryptography`](https://pypi.org/project/cryptography/) — Fernet + PBKDF2
- **Storage:** Local encrypted binary file (`vault.dat`)

---

## 📂 Project Structure

```
password-manager/
├── src/
│   ├── main.py          # Entry point — menu loop & program flow
│   ├── vault.py         # Read/write encrypted vault file
│   ├── encryption.py    # Fernet encryption & PBKDF2 key derivation
│   └── display.py       # All terminal output formatting
├── screenshots/
│   ├── 01_vault_setup_and_add.png
│   └── 02_view_reveal_and_delete.png
├── docs/
│   └── DOCUMENTATION.md
├── requirements.txt
├── .gitignore
└── README.md
```

> **Note:** `vault.dat` is created automatically on first run and
> should **not** be committed to GitHub (it is listed in `.gitignore`).

---

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/<your-username>/password-manager.git
cd password-manager
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the app
```bash
cd src
python main.py
```

---

## 🖥️ Usage

**First run — create your vault:**
```
🔐  PASSWORD MANAGER (CLI)
Secured with Fernet Encryption (AES-128-CBC)

  [i] No vault found. Creating a new vault.
  Set master password: ********
  Confirm master password: ********
  [✓] Vault created and locked with your master password.
```

**Add a password:**
```
MENU -> 1. Add a new password
  Service name : GitHub
  Username     : vimal123
  Password     : ************
  [✓] Entry #1 for "GitHub" saved and encrypted.
```

**View all entries:**
```
  ID    SERVICE          USERNAME           SAVED ON
  1     GitHub           vimal123           2026-06-19
  2     Gmail            vimal@gmail.com    2026-06-19
```

**Wrong master password:**
```
  Enter master password: ********
  [✗] Wrong master password. Access denied.
```

---

## 📸 Screenshots

See the [`screenshots/`](./screenshots) folder for output examples.

---

## 📖 Documentation

See [`docs/DOCUMENTATION.md`](./docs/DOCUMENTATION.md) for full technical documentation.

---

## 🙋 Author

**Amit Singh**  
Intern ID: CITS6383
