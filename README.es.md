![CyberShield Encryptor](cybershieldencryptor_BANNER.jpg)


# CyberShield Encryptor

🌐 [English](README.md) · **Español**

[![Tests](https://github.com/AJulianSec/CyberShield-BlueTeam-Tool/actions/workflows/tests.yml/badge.svg)](https://github.com/AJulianSec/CyberShield-BlueTeam-Tool/actions/workflows/tests.yml) [![CodeQL](https://github.com/AJulianSec/CyberShield-BlueTeam-Tool/actions/workflows/codeql.yml/badge.svg)](https://github.com/AJulianSec/CyberShield-BlueTeam-Tool/actions/workflows/codeql.yml) ![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white) ![Licencia PolyForm Strict](https://img.shields.io/badge/licencia-PolyForm%20Strict-blue)

**Solo para uso educativo, ético y autorizado.**  
CyberShield Encryptor está pensado para aprender, para la investigación ética en ciberseguridad y para auditorías defensivas autorizadas. **NO uses este software para actividades ilegales o dañinas.**

---

## Índice

- [Descripción general](#descripción-general)
- [Funciones](#funciones)
- [Instalación](#instalación)
- [Tests](#tests)
- [Verificar el código fuente](#verificar-el-código-fuente)
- [Selección de idioma](#selección-de-idioma)
- [Línea de comandos](#línea-de-comandos)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Notas de criptografía](#notas-de-criptografía)
- [Limitaciones](#limitaciones)
- [Política de seguridad](#política-de-seguridad)
- [Uso responsable](#uso-responsable)
- [Licencia](#licencia)

---

## Descripción general

CyberShield Encryptor es una herramienta en Python con **interfaz gráfica y línea de comandos** que comparten el mismo núcleo. Está hecha para estudiantes de ciberseguridad y prácticas defensivas. Permite:

- Puntuar la **fortaleza de una contraseña según cómo la rompe un atacante**: primero diccionarios, contraseñas filtradas, años, patrones de teclado y leetspeak, no solo la longitud.
- Mostrar **dos estimaciones en paralelo**, ataque realista y fuerza bruta pura, para ver por qué `Verano2024` parece segura y no lo es.
- Dar **sugerencias concretas** (en español e inglés) sobre lo que hace débil una contraseña.
- Comprobar si una contraseña ha **aparecido en filtraciones conocidas** (Have I Been Pwned) sin enviarla: solo salen del equipo 5 caracteres de su hash SHA-1.
- Estimar el tiempo de ruptura para distintos perfiles de atacante:
  - PC doméstico (~1 millón/s)
  - GPU de gama alta (~1000 millones/s)
  - Superordenador (~1 billón/s)
- Cifrar y descifrar texto con:
  - **Cifrado César**
  - **Cifrado XOR**
  - **AES-128 / AES-256 en modo GCM**, con derivación de clave PBKDF2-HMAC-SHA256

La interfaz gráfica usa **ttkbootstrap**: es moderna, redimensionable y da información visual (barras de progreso y códigos de color).

---

## Funciones

- **Analizador de contraseñas**
  - Usa [zxcvbn](https://github.com/dwolfhub/zxcvbn-python) (el estimador creado en Dropbox) más una lista de palabras comunes en español y catalán, que los diccionarios en inglés de zxcvbn no incluyen.
  - Detecta palabras de diccionario, contraseñas filtradas, años y fechas, secuencias, repeticiones, patrones de teclado y leetspeak (`P@ssw0rd`).
  - Puntúa de 0 (muy débil) a 4 (fuerte) con un medidor de colores y un consejo por cada debilidad encontrada.
  - Muestra el tiempo de ruptura realista junto al de fuerza bruta pura para cada perfil de atacante.

  | Contraseña | Ataque realista (GPU) | Fuerza bruta pura (GPU) | Puntuación |
  |---|---|---|---|
  | `Verano2024` | al instante | 27 años | Débil |
  | `P@ssw0rd` | al instante | 70 días | Muy débil |
  | `tR7#kq!2vLp9xZ` | 1,2 días | más de un millón de años | Fuerte |

  ![Analizador que puntúa Verano2024 como débil y la encuentra 3160 veces en filtraciones conocidas](docs/password-analyzer.png)

- **Comprobación de contraseñas filtradas (opcional, en línea)**
  - Usa la API *range* de Have I Been Pwned con k-anonimato: el hash SHA-1 se calcula en local, solo se envían sus 5 primeros caracteres hexadecimales y el servicio responde con todos los sufijos que comparten ese prefijo. La comparación se hace en tu equipo.
  - Se pide `Add-Padding` para que el tamaño de la respuesta tampoco revele nada.
  - Solo se ejecuta al pulsar el botón (o con `--check-leaks`); no se envía nada mientras escribes.

- **Cifrado y descifrado de texto**
  - AES-128 y AES-256 (GCM). César y XOR se incluyen solo como ejemplos didácticos.
  - Interfaz sencilla para cifrar o descifrar texto con una clave o un parámetro.
  - Herramienta educativa para entender las bases del cifrado.
  - Cifra o descifra archivos completos con AES-GCM.

- **Interfaz gráfica y línea de comandos**
  - Interfaz ttkbootstrap en español e inglés.
  - `cybershield-cli` para usarlo en scripts: comandos `password`, `text` y `file`.
  - Nunca se sobrescriben archivos existentes, salvo con `--force`.

- **Tests**
  - Los tests unitarios se ejecutan en Windows con GitHub Actions en cada push.

---

## Instalación

### Descarga (Windows)

Cada [release](https://github.com/AJulianSec/CyberShield-BlueTeam-Tool/releases) incluye `CyberShield.exe` (ventana), `cybershield-cli.exe` (línea de comandos) y `SHA256SUMS.txt`. Los genera GitHub Actions a partir del código etiquetado, así que puedes comprobar la descarga antes de ejecutarla:

```powershell
Get-FileHash .\CyberShield.exe -Algorithm SHA256   # debe coincidir con la línea de SHA256SUMS.txt
```

### Desde el código fuente

Requiere Python 3.11 o superior.

#### 1. Clonar el repositorio
```bash
git clone https://github.com/AJulianSec/CyberShield-BlueTeam-Tool.git
cd CyberShield-BlueTeam-Tool
```

#### 2. Crear un entorno e instalar las dependencias
```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux / macOS
python -m pip install -U pip
python -m pip install -r requirements.txt
```

#### 3. Ejecutar la aplicación
```bash
python cybershield_encryptor.py            # ventana
python cybershield_cli.py password         # línea de comandos
```

El comando `cybershield-cli` que se usa más abajo existe después de `python -m pip install .`, o con el `cybershield-cli.exe` de una release. Sin instalarlo, escribe `python cybershield_cli.py` en su lugar.

## Tests

```bash
python -m unittest discover -p "test_*.py"
```

Los tests incluyen regresiones de la puntuación antigua, basada solo en fuerza bruta (por ejemplo, `Verano2024` no puede puntuarse como fuerte).

## Verificar el código fuente

Cada commit se identifica por su hash de Git, y GitHub Actions ejecuta los tests en cada push. Una tabla de hashes dentro de este README no demostraría la integridad: quien pueda cambiar el código también puede cambiar la tabla, y además queda desfasada con cada commit. Para verificar una descarga, compárala con una release etiquetada en GitHub o comprueba el hash del commit con `git log`.

## Selección de idioma

El inglés es el idioma por defecto de la aplicación y de la línea de comandos. El español está disponible en la interfaz gráfica con el selector **Language** y en la línea de comandos con `--language es`.

```bash
cybershield-cli --language es password
python cybershield_encryptor.py
```

## Línea de comandos

```bash
cybershield-cli password
cybershield-cli password --check-leaks
cybershield-cli text encrypt --value "Texto de auditoría autorizada"
cybershield-cli text decrypt
cybershield-cli file encrypt report.pdf report.pdf.cyber
cybershield-cli file decrypt report.pdf.cyber report.pdf
```

La contraseña se pide sin mostrarla en pantalla. En scripts se puede pasar por una tubería, como primera línea de la entrada estándar:

```powershell
"Verano2024" | cybershield-cli --language es password --check-leaks   # código de salida 1: filtrada
```

`password --check-leaks` termina con 0 (no encontrada), 1 (encontrada en filtraciones) o 2 (servicio no disponible), así que sirve para scripts. Las operaciones con archivos tienen un límite de seguridad de 512 MiB y nunca sobrescriben un destino existente, salvo con `--force`.

## Estructura del proyecto

```text
cybershield_core.py       Núcleo compartido: criptografía y análisis de contraseñas
cybershield_cli.py        Línea de comandos no interactiva
cybershield_encryptor.py  Interfaz gráfica Tkinter/ttkbootstrap (usa el núcleo, sin lógica duplicada)
cybershield_i18n.py       Textos en inglés y español
test_cybershield_encryptor.py
pyproject.toml
requirements.txt
```

## Notas de criptografía

- AES-128 y AES-256 usan AES-GCM, PBKDF2-HMAC-SHA256 con 600 000 iteraciones, salt aleatorio y nonce aleatorio.
- La autenticación de GCM rechaza las claves incorrectas y los textos cifrados modificados.
- El formato v2 (`CS2` para texto, `CSF2` para archivos) también autentica toda la cabecera (formato, tamaño de clave, salt y nonce) como datos asociados de GCM, así que se detecta el cambio de cualquier byte de la cabecera. Los archivos y textos de versiones anteriores (v1) se pueden seguir descifrando.
- César y XOR son transformaciones educativas, no cifrado seguro.
- Los tiempos de ruptura son estimaciones. Un ataque real depende también de cómo se guarda la contraseña: un sitio que usa bcrypt o Argon2 frena al atacante varios órdenes de magnitud frente a un hash rápido sin salt.

## Limitaciones

- Es una herramienta para aprender, no un gestor de contraseñas ni un sustituto de un software de cifrado auditado.
- No hay recuperación de claves: si olvidas la contraseña de un archivo cifrado, el contenido se pierde.
- El estimador conoce el inglés y palabras comunes en español y catalán. Una contraseña débil en otro idioma puede recibir una puntuación demasiado alta.
- La comprobación de filtraciones necesita Internet. «No encontrada» significa que no está en esa base de datos, no que la contraseña sea segura.

## Política de seguridad

Para informar de una vulnerabilidad en privado, consulta [SECURITY.md](SECURITY.md).

## Uso responsable

Úsala para aprender y para proteger tus datos, o datos que tengas permiso para tratar. No la uses para bloquear archivos ajenos, ocultar actividades ilegales ni atacar cuentas.

No es aceptable usar este proyecto para actividades ilegales o dañinas. El permiso para usar el código no es permiso para acceder a sistemas ajenos. Eres responsable del uso que hagas.

## Licencia

[PolyForm Strict 1.0.0](LICENSE) ([página oficial](https://polyformproject.org/licenses/strict/1.0.0)). Gratis para uso no comercial. No puedes venderlo, redistribuirlo, modificarlo ni crear obras nuevas a partir de él. El código es público para leerlo y aprender, pero esta no es una licencia de código abierto.

Las versiones publicadas antes del 28 de diciembre de 2026 salieron con la licencia MIT y la conservan. Las dependencias de terceros mantienen sus propias licencias.

## Autor

Desarrollado por **Adrià Julián** como proyecto educativo de ciberseguridad.
