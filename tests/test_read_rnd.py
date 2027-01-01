"""READ tras ": " y RND(0) (seccion 33 de CONTINUIDAD).
Valores de un C64 de serie medidos en VICE como caja negra:
- `10 READ A$: DATA X` lee X (antes ?OUT OF DATA: la busqueda de DATA no
  saltaba el espacio tras ":").
- RND(0) da un numero distinto en cada llamada: toma la semilla del
  temporizador A del CIA1 y del reloj TOD ($DC04/$DC05/$DC08/$DC09). Aqui el
  arnes no cuenta esos registros, asi que se fijan a mano y se comprueba que
  RND(0) cambia con ellos y queda entre 0 y 1.
"""
import sys
from arnes import Maquina

def caso(nombre, cond):
    print(("OK  " if cond else "FALLO ") + nombre)
    return cond

def salida(texto, antes=None):
    m = Maquina()
    if antes:
        m.correr(3_000_000)
        antes(m)
    m.teclear(texto, 60_000_000)
    return [l.strip() for l in m.pantalla() if l.strip()]

def main():
    ok = True
    v = salida(b'10 READ A$: DATA X\r20 READ B$:  DATA Y\r'
               b'30 PRINT"R=";A$;B$\rRUN\r')
    ok &= caso('READ con DATA tras ": " y tras ":  " -> R=XY', "R=XY" in v)
    v = salida(b'10 DATA 1,2:READ A,B,C\r20 DATA 3\r30 PRINT A+B+C\rRUN\r')
    ok &= caso("READ normal sigue igual (6)", "6" in v)
    v = salida(b'10 READ A\r20 REM DATA 5\rRUN\r')
    ok &= caso("DATA dentro de REM no cuenta", any("OUT OF DATA" in l for l in v))

    def cia(vals):
        def poner(m):
            for a, x in zip((0xDC04, 0xDC05, 0xDC08, 0xDC09), vals):
                m.mem[a] = x
        return poner
    def rnd(vals):
        v = salida(b'PRINT RND(0)\r', cia(vals))
        return v[v.index("PRINT RND(0)") + 1]
    r1 = rnd((0x12, 0x34, 0x05, 0x21))
    r2 = rnd((0x9A, 0x07, 0x03, 0x44))
    num = lambda s: float(s.replace(" ", ""))
    ok &= caso("RND(0) depende del CIA1 (%s / %s)" % (r1, r2),
               r1 != r2 and 0 <= num(r1) < 1 and 0 <= num(r2) < 1)
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
