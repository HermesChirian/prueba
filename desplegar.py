"""Compila RegistroDocumentos.sol y lo despliega en el nodo local.

Guarda la dirección y el ABI en despliegue.json para que los demás scripts lo usen.
Uso:  python desplegar.py
"""
import json

import solcx

from comun import DESPLIEGUE, RAIZ, conectar

VERSION_SOLC = "0.8.28"

solcx.install_solc(VERSION_SOLC)  # no hace nada si ya está descargado
compilado = solcx.compile_files(
    [str(RAIZ / "contratos" / "RegistroDocumentos.sol")],
    output_values=["abi", "bin"],
    solc_version=VERSION_SOLC,
    evm_version="paris",
)
_, artefacto = next(iter(compilado.items()))

w3 = conectar()
Contrato = w3.eth.contract(abi=artefacto["abi"], bytecode=artefacto["bin"])
tx = Contrato.constructor().transact()
recibo = w3.eth.wait_for_transaction_receipt(tx)

DESPLIEGUE.write_text(json.dumps(
    {"direccion": recibo.contractAddress, "abi": artefacto["abi"]}, indent=2))
print(f"Contrato desplegado en {recibo.contractAddress} (bloque {recibo.blockNumber})")
print(f"Transacción: {tx.hex()}")
