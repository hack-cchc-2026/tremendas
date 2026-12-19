from comun.parametros import ROLES

PERMITIDOS = {
    "0": [],
    "A": ["B", "C", "D"],
    "B": ["A", "B", "C", "D"],
    "C": ["A", "B", "D"],
    "D": ["A", "B", "C", "E"],
    "E": ["D"],
    "F": []
}

CON_NUMERO = ["B", "E"]


def valido(ident):
    if (len(ident) == 0):
        return False
    rol = ident[0]
    if (rol not in ROLES):
        return False
    resto = ident[1:]
    if (rol in CON_NUMERO):
        return (resto.isascii() and resto.isdigit() and len(resto) <= 9 and not resto.startswith("0"))
    return (resto == "")


def numero(ident):
    if (ident[1:].isdigit()):
        return int(ident[1:])
    return 0


def puede(origen, destino):
    if (not valido(origen) or not valido(destino)):
        return False
    if (origen == destino):
        return False
    if (destino[0] not in PERMITIDOS[origen[0]]):
        return False
    if (origen[0] == "B" and destino[0] == "B"):
        return (abs(numero(origen) - numero(destino)) == 1)
    return True
