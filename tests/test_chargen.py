"""Juego de caracteres (bin/chargen.bin), ver licenses/chargen/NOTICE.md.

- SHA-256 fijo: cualquier cambio en la fuente tiene que ser deliberado.
- Mitades inversas (128-255) = NOT de la normal, en los dos juegos.
- Coherencia entre juegos: letras A-Z del juego 1 (1-26) = mayusculas del
  juego 2 (65-90), y codigos 32-63 (espacio, signos, digitos) iguales.
"""
import hashlib, sys
from arnes import _ruta

SHA = "9ba95bacc31b839f763b8c4085c75a2f83ce65caef177c0d83ce8a9c6d3f2390"

def caso(nombre, cond, extra=""):
    print(("OK  " if cond else "FALLO ") + nombre + (" " + extra if extra else ""))
    return cond

def main():
    d = open(_ruta("chargen.bin"), "rb").read()
    g = lambda s, i: d[s * 2048 + i * 8: s * 2048 + i * 8 + 8]
    ok = caso("4096 bytes", len(d) == 4096, str(len(d)))
    ok &= caso("SHA-256", hashlib.sha256(d).hexdigest() == SHA,
               hashlib.sha256(d).hexdigest())
    for s in (0, 1):
        mal = [i for i in range(128)
               if bytes(b ^ 0xFF for b in g(s, i)) != g(s, 128 + i)]
        ok &= caso("juego %d: inversas = NOT" % (s + 1), not mal, str(mal))
    mal = [chr(64 + i) for i in range(1, 27) if g(0, i) != g(1, 64 + i)]
    ok &= caso("A-Z del juego 1 = mayusculas del juego 2", not mal, str(mal))
    mal = [i for i in range(32, 64) if g(0, i) != g(1, i)]
    ok &= caso("codigos 32-63 iguales en los dos juegos", not mal, str(mal))
    print("TODO OK" if ok else "HAY FALLOS")
    sys.exit(0 if ok else 1)

main()
