"""Ficheros de datos en cinta (OPEN lf,1,sa) con el arnes de tests/cinta.py.

Interfaz publica (Programmer's Reference Guide, Mapping the C64 166/828) y
comportamiento del C64 observado como caja negra en VICE:
- OPEN con SA 1 o 2 graba una cabecera de tipo 4 con el nombre; cada 191
  bytes se graba un bloque de 192 (tipo 2 + datos); CLOSE pone un 0 tras
  el ultimo dato y graba el bloque; con SA=2 graba ademas una cabecera de
  tipo 5 (fin de cinta).
- OPEN con SA 0 busca la cabecera de tipo 4 por nombre; CHRIN devuelve los
  datos y ST=64 en el ultimo (el siguiente es el 0), tambien cuando el
  ultimo dato cierra un bloque (mira el bloque siguiente).
La grabacion se decodifica con tests/tapgen.py, escrito aparte del KERNAL;
la lectura usa cintas generadas con el mismo modelo y la propia grabacion.
"""
import sys
from cinta import Datasette
import tapgen

OPEN, CLOSE, CHKIN, CHKOUT = 0xFFC0, 0xFFC3, 0xFFC6, 0xFFC9
CLRCHN, CHRIN, CHROUT = 0xFFCC, 0xFFCF, 0xFFD2


def caso(nombre, cond, extra=""):
    print(("OK  " if cond else "FALLO ") + nombre + (" " + str(extra) if extra else ""))
    return cond


def grabar(nombre, datos, sa):
    d = Datasette()
    d.arrancar()
    d.flancos = []
    d.setnam(nombre)
    d.setlfs(1, 1, sa)
    r = [d.llamar(OPEN)]
    r.append(d.llamar(CHKOUT, x=1))
    for v in datos:
        r.append(d.llamar(CHROUT, a=v))
    r.append(d.llamar(CLRCHN))
    r.append(d.llamar(CLOSE, a=1))
    base = d.flancos[0] if d.flancos else 0
    return r, [f - base for f in d.flancos]


def leer(nombre, cinta, maximo=1000):
    d = Datasette()
    d.arrancar()
    d.cinta, d.t0 = cinta, None
    d.setnam(nombre)
    d.setlfs(1, 1, 0)
    r = d.llamar(OPEN)
    if r is None or r['c']:
        return r, [], []
    d.llamar(CHKIN, x=1)
    out, st = [], []
    while len(out) < maximo:
        rr = d.llamar(CHRIN)
        if rr is None:
            break
        out.append(rr['a'])
        st.append(d.mq.mem[0x90])
        if st[-1] & 0x40:
            break
    d.llamar(CLRCHN)
    d.llamar(CLOSE, a=1)
    return r, out, st


def bloques(flancos):
    """Bloques decodificados (una entrada por bloque: la copia 1)."""
    b = tapgen.decodificar(flancos)
    return [(c[1][9:-1], c[2]) for c in b[0::2]]


def main():
    ok = True
    DATOS = bytes((i * 37 + 1) % 255 + 1 for i in range(250))   # sin ceros

    # --- grabar 250 bytes con SA=2 ---
    r, fl = grabar(b"DATOS", DATOS, 2)
    ok &= caso("OPEN/CHROUT/CLOSE de escritura sin error",
               all(x is not None and x['c'] == 0 for x in r))
    bl = bloques(fl)
    ok &= caso("grabacion: cabecera, 2 bloques de datos y fin de cinta",
               len(bl) == 4 and all(c for _, c in bl), [len(x) for x, _ in bl])
    if len(bl) == 4:
        cab, b1, b2, fin = (x for x, _ in bl)
        ok &= caso("cabecera de tipo 4 con el nombre y relleno de espacios",
                   cab[0] == 4 and cab[5:21] == b"DATOS" + b" " * 11
                   and cab[21:] == b" " * 171)
        ok &= caso("bloque 1: tipo 2 y los primeros 191 datos",
                   b1[0] == 2 and b1[1:] == DATOS[:191])
        ok &= caso("bloque 2: tipo 2, los 59 restantes y un 0 detras",
                   b2[0] == 2 and b2[1:60] == DATOS[191:] and b2[60] == 0)
        ok &= caso("cabecera de fin de cinta (tipo 5) sin nombre",
                   fin[0] == 5 and fin[5:] == b" " * 187)

    # --- leer lo grabado ---
    rr, out, st = leer(b"DATOS", fl)
    ok &= caso("OPEN de lectura encuentra el fichero", rr is not None and rr['c'] == 0)
    ok &= caso("CHRIN devuelve los 250 bytes", bytes(out) == DATOS, len(out))
    ok &= caso("ST=64 solo en el ultimo", st[-1:] == [64] and not any(st[:-1]))

    # --- 191 bytes justos: el fin esta en el bloque siguiente ---
    D191 = DATOS[:191]
    r, fl = grabar(b"JUSTO", D191, 1)
    bl = bloques(fl)
    ok &= caso("191 bytes con SA=1: cabecera, bloque lleno y bloque con el 0, sin fin de cinta",
               len(bl) == 3 and bl[1][0][1:] == D191 and bl[2][0][:2] == b"\x02\x00",
               [len(x) for x, _ in bl])
    rr, out, st = leer(b"JUSTO", fl)
    ok &= caso("191 bytes: ST=64 en el ultimo (mira el bloque siguiente)",
               bytes(out) == D191 and st[-1:] == [64] and not any(st[:-1]), len(out))

    # --- cinta generada: un programa y un fichero de datos detras ---
    G = 400                                             # guias cortas: mas rapido
    prog = tapgen.programa(b"PROG", 0x0801, [1, 2, 3], tipo=1)
    datos = tapgen.fichero_datos(b"OTRO", b"HOLA\r", guia_cab=G, guia_datos=G) + \
        tapgen.fichero_datos(b"DATOS", b"UNO\rDOS\r", fin_de_cinta=True,
                             guia_cab=G, guia_datos=G)
    cinta = tapgen.instantes(prog + datos)
    rr, out, st = leer(b"DATOS", cinta)
    ok &= caso("lectura por nombre: salta el programa y el otro fichero",
               rr is not None and rr['c'] == 0 and bytes(out) == b"UNO\rDOS\r", bytes(out))
    rr, out, st = leer(b"NADA", tapgen.instantes(datos))
    ok &= caso("fichero inexistente: FILE NOT FOUND al llegar al fin de cinta",
               rr is not None and rr['c'] == 1 and rr['a'] == 4, rr)

    print("RESULTADO:", "OK" if ok else "FALLO", " ficheros de datos en cinta")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
