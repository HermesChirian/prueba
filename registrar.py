"""Registra en la blockchain la huella de un documento, protegida con un secreto aleatorio.

La primera vez genera <archivo>.secreto junto al documento. GUÁRDALO: sin él
no se puede verificar el documento más adelante. Nunca se sube a la blockchain.

Uso:  python registrar.py Hola.pdf
"""
import sys

from comun import conectar, contrato, crear_secreto, huella, ruta_secreto

if len(sys.argv) != 2:
    sys.exit("Uso: python registrar.py <archivo>")

ruta = sys.argv[1]
w3 = conectar()
c = contrato(w3)
secreto = crear_secreto(ruta)
h = huella(ruta, secreto)

if c.functions.consultar(h).call()[1] != 0:
    sys.exit(f"La huella de {ruta} ya estaba registrada. Usa verificar.py para ver los datos.")

tx = c.functions.registrar(h).transact()
recibo = w3.eth.wait_for_transaction_receipt(tx)
evento = c.events.DocumentoRegistrado().process_receipt(recibo)[0]["args"]

print(f"Documento:   {ruta}")
print(f"Secreto:     {ruta_secreto(ruta)}  (guárdalo; no se sube a la cadena)")
print(f"Huella:      {h.hex()}")
print(f"Autor:       {evento['autor']}")
print(f"Bloque:      {recibo.blockNumber}")
print(f"Transacción: {tx.hex()}")
