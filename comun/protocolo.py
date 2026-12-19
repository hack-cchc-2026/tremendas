import json
import struct

TAM_HEADER = 4


def leer(sock, n):
    buf = bytearray()
    while (len(buf) < n):
        trozo = sock.recv(n - len(buf))
        if (not trozo):
            raise EOFError("Conexión cerrada")
        buf.extend(trozo)
    return bytes(buf)


def enviar(sock, dic):
    datos = json.dumps(dic).encode("utf-8")
    sock.sendall(struct.pack(">I", len(datos)) + datos)


def recibir(sock):
    head = leer(sock, TAM_HEADER)
    largo = struct.unpack(">I", head)[0]
    return json.loads(leer(sock, largo).decode("utf-8"))
