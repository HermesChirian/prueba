"""Utilidades compartidas: conexión al nodo, huella del PDF y acceso al contrato."""
import hashlib
import hmac
import json
import os
import secrets
import sys
from pathlib import Path

from web3 import Web3

RPC_URL = "http://127.0.0.1:8545"
RAIZ = Path(__file__).parent
DESPLIEGUE = RAIZ / "despliegue.json"


def conectar() -> Web3:
    w3 = Web3(Web3.HTTPProvider(RPC_URL))
    if not w3.is_connected():
        sys.exit(f"No hay nodo en {RPC_URL}. Arráncalo antes con: python nodo.py")
    w3.eth.default_account = w3.eth.accounts[0]
    return w3


def huella(ruta: str, secreto: bytes) -> bytes:
    """HMAC-SHA256 del archivo con un secreto aleatorio (32 bytes).

    Sin el secreto nadie puede recalcular ni adivinar la huella, aunque el
    documento sea una plantilla conocida. HMAC es la forma estándar de combinar
    clave y mensaje (evita los problemas de concatenar salt + datos a mano).
    """
    h = hmac.new(secreto, digestmod=hashlib.sha256)
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(65536), b""):
            h.update(bloque)
    return h.digest()


def ruta_secreto(ruta: str) -> Path:
    return Path(ruta + ".secreto")


def crear_secreto(ruta: str) -> bytes:
    """Genera un secreto aleatorio de 32 bytes y lo guarda junto al documento (permisos 600)."""
    destino = ruta_secreto(ruta)
    if destino.exists():
        return leer_secreto(str(destino))
    secreto = secrets.token_bytes(32)
    fd = os.open(destino, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(secreto.hex() + "\n")
    return secreto


def leer_secreto(ruta_archivo_secreto: str) -> bytes:
    p = Path(ruta_archivo_secreto)
    if not p.exists():
        sys.exit(f"Falta el archivo de secreto {p}. Sin él no se puede verificar el documento.")
    try:
        secreto = bytes.fromhex(p.read_text().strip())
    except ValueError:
        sys.exit(f"El archivo {p} no contiene un secreto válido.")
    if len(secreto) != 32:
        sys.exit(f"El archivo {p} no contiene un secreto de 32 bytes.")
    return secreto


def contrato(w3: Web3):
    if not DESPLIEGUE.exists():
        sys.exit("No hay contrato desplegado. Ejecuta antes: python desplegar.py")
    datos = json.loads(DESPLIEGUE.read_text())
    if not w3.eth.get_code(datos["direccion"]):
        sys.exit("El contrato no existe en este nodo (¿lo reiniciaste?). "
                 "Vuelve a ejecutar: python desplegar.py")
    return w3.eth.contract(address=datos["direccion"], abi=datos["abi"])
