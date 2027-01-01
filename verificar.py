"""Comprueba si la huella de un documento está registrada en la blockchain.

Necesita el documento y su archivo de secreto. Por defecto busca <archivo>.secreto;
se puede indicar otro como segundo argumento.

Uso:  python verificar.py Hola.pdf [ruta/al/archivo.secreto]
"""
import sys
from datetime import datetime, timezone

from comun import conectar, contrato, huella, leer_secreto, ruta_secreto

if len(sys.argv) not in (2, 3):
    sys.exit("Uso: python verificar.py <archivo> [archivo.secreto]")

ruta = sys.argv[1]
archivo_secreto = sys.argv[2] if len(sys.argv) == 3 else str(ruta_secreto(ruta))
c = contrato(conectar())
h = huella(ruta, leer_secreto(archivo_secreto))
autor, fecha, bloque = c.functions.consultar(h).call()

print(f"Documento: {ruta}")
print(f"Secreto:   {archivo_secreto}")
print(f"Huella:    {h.hex()}")
if fecha == 0:
    print("NO REGISTRADO: el documento ha sido modificado, el secreto no corresponde "
          "o nunca se registró.")
    sys.exit(1)

print("VERIFICADO: el documento es idéntico al registrado.")
print(f"Autor:     {autor}")
print(f"Fecha:     {datetime.fromtimestamp(fecha, timezone.utc):%Y-%m-%d %H:%M:%S} UTC")
print(f"Bloque:    {bloque}")
