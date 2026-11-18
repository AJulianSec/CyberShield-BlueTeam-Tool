![CyberShield Encryptor](cybershieldencryptor_BANNER.jpg)


# CyberShield Encryptor 
⚠️ **Educational, Ethical, and Professional Use Only**  
CyberShield Encryptor is designed for learning, ethical cybersecurity research, and authorized defensive auditing. **Do NOT use this software for illegal or harmful activities.**

---

## Overview

CyberShield Encryptor is a **Python GUI application** for blue teams, cybersecurity students, and ethical hackers. It helps users:

- Evaluate **password strength** with interactive feedback.
- Generate **security suggestions** for stronger passwords.
- Estimate **brute-force cracking times** for different attacker profiles:
  - Home PC (~1M/sec)
  - High-end GPU (~1B/sec)
  - Supercomputer (~1T/sec)
- Encrypt and decrypt text using:
  - **Caesar Cipher**
  - **XOR Cipher**
  - **AES-128 / AES-256** (if `cryptography` library is installed)

The GUI is built with **ttkbootstrap** for a modern, resizable interface with visual feedback (progress bars and color codes).

---

## Features

- **Password Strength Analyzer**
  - Checks for length, lowercase, uppercase, numbers, and symbols.
  - Provides recommendations for improvement.
  - Displays a strength meter with visual color coding.
  - Estimates brute-force attack time for multiple attacker profiles.

- **Text Encryption & Decryption**
  - Supports Caesar, XOR, AES-128, and AES-256 (if available).
  - Simple interface to encrypt or decrypt text with a key or parameter.
  - Educational tool for understanding encryption basics.
  - Encrypt or decrypt complete files with AES-GCM.

- **User-Friendly GUI**
  - Modern, resizable design with ttkbootstrap (`superhero` theme).
  - Clear labeling and guided workflows.
  - Progress bars and visual cues for feedback.

- **Security Best Practices**
  - Encourages strong password policies.
  - Designed for learning and defensive use.

---

##  Installation & Execution

### 1. Clone the Repository
```bash
git clone https://github.com/AJulianSec/CyberShield-BlueTeam-Tool.git
cd CyberShield-BlueTeam-Tool
```

### 2. Create an Environment and Install Dependencies
```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -U pip
python -m pip install -r requirements.txt
```

### 3. Run the Application
```bash
python cybershield_encryptor.py
```

## Testing

```bash
python -m unittest test_cybershield_encryptor.py
```

## Language Selection

English is the default application and CLI language. Spanish is available in the graphical interface through the **Language** selector and in the CLI with `--language es`.

```bash
cybershield-cli --language es password
python cybershield_encryptor.py
```

## Command-Line Interface

```bash
cybershield-cli password
cybershield-cli text encrypt --value "Authorized audit text"
cybershield-cli text decrypt
cybershield-cli file encrypt report.pdf report.pdf.cyber
cybershield-cli file decrypt report.pdf.cyber report.pdf
```

File operations use a 512 MiB safe limit and never overwrite an existing destination unless `--force` is supplied.

## Project Structure

```text
cybershield_core.py       Shared cryptographic and password-analysis implementation
cybershield_cli.py        Non-interactive command-line interface
cybershield_encryptor.py  Tkinter/ttkbootstrap graphical interface
test_cybershield_encryptor.py
pyproject.toml
requirements.txt
```

## Cryptography Notes

- AES-128 and AES-256 use AES-GCM, PBKDF2-HMAC-SHA256 with 600,000 iterations, random salt and random nonce.
- GCM authentication rejects wrong keys and modified ciphertext.
- Caesar and XOR are educational transformations, not secure encryption.
- Brute-force estimates are approximations and do not model real attack constraints.





