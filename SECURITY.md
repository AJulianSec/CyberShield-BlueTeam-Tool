# Security Policy

🌐 **English** · [Español](#español)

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

---

<a id="español"></a>
## Español

### Versiones con soporte

| Versión | Con soporte |
| ------- | ----------- |
| 1.3.x | :white_check_mark: |
| < 1.3 | :x: |

### Cómo informar de una vulnerabilidad

No publiques una vulnerabilidad antes de que haya una corrección disponible.
Informa en privado con la función de avisos privados de vulnerabilidades de GitHub en este repositorio.
Incluye la versión afectada, los pasos para reproducirla, el impacto y, si es útil, una propuesta de solución.

### Consideraciones de seguridad

- AES-GCM aporta confidencialidad y autenticación.
- PBKDF2-HMAC-SHA256 usa un salt aleatorio por cada mensaje o archivo y 600 000 iteraciones.
- Se rechazan los textos cifrados manipulados y las contraseñas incorrectas.
- César y XOR son transformaciones educativas y no deben usarse para proteger datos sensibles.
- Las estimaciones de fortaleza son informativas y no garantizan resistencia frente a ataques reales.
