"""Blockchain Ethereum local, 100 % Python, para pruebas.

Levanta un nodo JSON-RPC en http://127.0.0.1:8545 respaldado por eth-tester/py-evm.
Trae 10 cuentas de prueba con saldo. Los datos viven en memoria: al parar el nodo
(Ctrl+C) la cadena se pierde y hay que volver a desplegar el contrato.

Uso:  python nodo.py
"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock

from web3 import EthereumTesterProvider, Web3

HOST, PUERTO = "127.0.0.1", 8545
proveedor = EthereumTesterProvider()
# request_func aplica el middleware que traduce entre JSON-RPC y eth-tester
_w3 = Web3(proveedor, middleware=[])
rpc = proveedor.request_func(_w3, _w3.middleware_onion)
cerrojo = Lock()


def atender(peticion: dict) -> dict:
    with cerrojo:
        respuesta = rpc(peticion["method"], peticion.get("params", []))
    respuesta = dict(respuesta)
    respuesta["jsonrpc"] = "2.0"
    respuesta["id"] = peticion.get("id")
    return respuesta


class Manejador(BaseHTTPRequestHandler):
    def do_POST(self):
        cuerpo = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if isinstance(cuerpo, list):
            resultado = [atender(p) for p in cuerpo]
        else:
            resultado = atender(cuerpo)
        datos = json.dumps(resultado, default=_serializar).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def log_message(self, formato, *args):
        pass  # silencio: la salida útil la dan los scripts


def _serializar(valor):
    if isinstance(valor, (bytes, bytearray)):
        return "0x" + bytes(valor).hex()
    raise TypeError(f"No serializable: {type(valor)}")


if __name__ == "__main__":
    cuentas = rpc("eth_accounts", [])["result"]
    print(f"Nodo local escuchando en http://{HOST}:{PUERTO}")
    print(f"Cuenta por defecto: {cuentas[0]}")
    print("Ctrl+C para parar (la cadena se borra al parar).")
    try:
        ThreadingHTTPServer((HOST, PUERTO), Manejador).serve_forever()
    except KeyboardInterrupt:
        print("\nNodo detenido.")
