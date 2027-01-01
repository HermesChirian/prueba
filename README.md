# Registro de huellas de documentos en blockchain

Prototipo para aprender: registra en una blockchain Ethereum local la huella de un
documento (HMAC-SHA256 con un secreto aleatorio por documento) mediante un contrato
inteligente, y permite verificar después que el documento no se ha modificado.

El documento y su secreto **nunca** se suben a la cadena: solo la huella.

## Instalación

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Uso

Terminal 1 (blockchain local, déjala abierta):

```bash
python nodo.py
```

Terminal 2:

```bash
python desplegar.py              # publica el contrato (una vez por arranque del nodo)
python registrar.py Hola.pdf     # genera Hola.pdf.secreto y registra la huella
python verificar.py Hola.pdf     # comprueba el documento con su secreto
```

Guarda el archivo `.secreto` de cada documento: sin él no se puede verificar.
La cadena vive en memoria; al parar `nodo.py` se borra.

## Archivos

- `contratos/RegistroDocumentos.sol`: contrato inteligente (huella → autor, fecha, bloque).
- `nodo.py`: nodo Ethereum local en Python (eth-tester / py-evm) en `127.0.0.1:8545`.
- `desplegar.py`, `registrar.py`, `verificar.py`: scripts de uso.
- `comun.py`: conexión, cálculo de la huella y gestión del secreto.
