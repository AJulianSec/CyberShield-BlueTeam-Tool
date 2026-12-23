# Security Policy

## Supported Versions

| Version | Supported |
| ------- | --------- |
| 1.3.x | :white_check_mark: |
| < 1.3 | :x: |

## Reporting a Vulnerability

Do not publicly disclose vulnerabilities before a fix is available.
Report them privately through GitHub's private vulnerability reporting feature for this repository.
Include the affected version, reproduction steps, impact and, when useful, suggested remediation.

## Security Considerations

- AES-GCM provides confidentiality and authentication.
- PBKDF2-HMAC-SHA256 uses a per-envelope random salt and 600,000 iterations.
- Ciphertext tampering or incorrect passwords are rejected.
- Caesar and XOR are educational transformations and must not be used to protect sensitive data.
- Password strength estimates are informational and do not guarantee resistance to real attacks.
