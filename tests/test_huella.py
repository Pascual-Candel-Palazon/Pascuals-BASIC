"""Huella fija de las ROMs (issue #4, formato del README).

BASIC  offset $1FE9: "PBAS", version AAAA.MM.DD en ASCII y un 0.
KERNAL offset $1FF6: "PKRN".
Los tres primeros bytes deben diferir entre ROMs (vc64web compara 3).
Y la maquina sigue arrancando y ejecutando BASIC con la huella puesta.
"""
import re, sys
from arnes import Maquina, _ruta

def caso(nombre, cond, extra=""):
    print(("OK  " if cond else "FALLO ") + nombre + (" " + extra if extra else ""))
    return cond

def main():
    ok = True
    bas = open(_ruta("basic_c64.bin"), "rb").read()
    ker = open(_ruta("kernal_c64.bin"), "rb").read()

    ok &= caso("BASIC: PBAS en $1FE9", bas[0x1FE9:0x1FED] == b"PBAS",
               repr(bas[0x1FE9:0x1FED]))
    fin = bas.find(b"\x00", 0x1FED)
    ver = bas[0x1FED:fin] if fin > 0 else b""
    ok &= caso("BASIC: version AAAA.MM.DD terminada en 0",
               fin > 0 and re.fullmatch(rb"\d{4}\.\d{2}\.\d{2}", ver) is not None,
               repr(ver))
    ok &= caso("KERNAL: PKRN en $1FF6", ker[0x1FF6:0x1FFA] == b"PKRN",
               repr(ker[0x1FF6:0x1FFA]))
    ok &= caso("los 3 primeros bytes difieren entre ROMs",
               bas[0x1FE9:0x1FEC] != ker[0x1FF6:0x1FF9])
    ok &= caso("vectores del 6510 intactos tras la huella",
               ker[0x1FFA:0x2000] != b"\x00" * 6)

    mq = Maquina()
    mq.teclear(b'PRINT 6*7\r', 30_000_000)
    p = mq.pantalla()
    ok &= caso("arranca y ejecuta PRINT 6*7", any(f.strip() == "42" for f in p),
               repr([f.rstrip() for f in p if f.strip()][:6]))

    print("TODO OK" if ok else "HAY FALLOS")
    sys.exit(0 if ok else 1)

main()
