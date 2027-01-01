"""Teclado, graficos entre comillas y pi (seccion 33 de CONTINUIDAD).
Valores de un C64 de serie medidos como caja negra (VICE y la ROM original
en este mismo arnes, pulsando la matriz):
- SHIFT con + - @ * libra flecha da $DB $DD $BA $C0 $A9 $DE (pi); SHIFT+RETURN
  $8D; SHIFT+SPC $A0.
- C= con - * da $DC $DF; con flecha $DE; con la fila 0, 9 0 . : , ; = / <-
  HOME SPC, lo mismo que SHIFT; CTRL+<- da $06.
- Un grafico tecleado entre comillas se guarda como se tecleo ($A0-$BF, no
  $E0-$FF), y $DB-$DF llegan a la pantalla. Pi se lee de la pantalla como
  $FF: dentro de comillas se guarda $FF y fuera es el token de pi.
- CHR$(255) y CHR$(222) se imprimen como pi (codigo de pantalla $5E).
"""
import sys
from arnes import Maquina

def caso(nombre, cond):
    print(("OK  " if cond else "FALLO ") + nombre)
    return cond

LS, CBM, CTRL = (1, 7), (7, 5), (7, 2)
# (modificador, tecla (fila, bit), PETSCII esperado)
TECLAS = (
    (LS, (5, 0), 0xDB), (LS, (5, 3), 0xDD), (LS, (5, 6), 0xBA),
    (LS, (6, 1), 0xC0), (LS, (6, 0), 0xA9), (LS, (6, 6), 0xDE),
    (LS, (0, 1), 0x8D), (LS, (7, 4), 0xA0),
    (CBM, (5, 3), 0xDC), (CBM, (6, 1), 0xDF), (CBM, (6, 6), 0xDE),
    (CBM, (0, 0), 0x94), (CBM, (0, 1), 0x8D), (CBM, (4, 0), 0x29),
    (CBM, (4, 3), 0x30), (CBM, (5, 4), 0x3E), (CBM, (5, 5), 0x5B),
    (CBM, (5, 7), 0x3C), (CBM, (6, 2), 0x5D), (CBM, (6, 3), 0x93),
    (CBM, (6, 5), 0x3D), (CBM, (6, 7), 0x3F), (CBM, (7, 1), 0x5F),
    (CBM, (7, 4), 0xA0),
    (CTRL, (7, 1), 0x06),
    (CBM, (5, 0), 0xA6), (None, (6, 6), 0x5E),      # sin cambios
)

def teclas():
    ok = True
    pulsadas = set()
    m = Maquina(teclas_matriz=pulsadas)
    m.correr(3_000_000)
    m.mem.write(0xC000, [0x58, 0x4C, 0x01, 0xC0])   # CLI ; JMP $C001
    m.mpu.pc = 0xC000
    for mod, pos, esp in TECLAS:
        m.mem[0xC6] = 0
        pulsadas.clear()
        pulsadas.add(pos)
        if mod:
            pulsadas.add(mod)
        m.correr(120_000)
        pulsadas.clear()
        m.correr(120_000)
        got = m.mem[0x0277] if m.mem[0xC6] else None
        nom = {LS: "SHIFT", CBM: "C=", CTRL: "CTRL", None: "sola"}[mod]
        ok &= caso("%s + tecla %s -> $%02X" % (nom, pos, esp), got == esp)
    return ok

def programa(texto):
    """Teclea bytes por el bufer y devuelve la primera linea del programa."""
    m = Maquina()
    m.teclear(texto, 60_000_000)
    base = 0x0801
    fin = m.mem[base] | (m.mem[base + 1] << 8)
    return m, bytes(m.mem[base + 4:fin - 1]) if fin > base else b""

def main():
    ok = teclas()
    graf = bytes([0xA6, 0xB0, 0xBA, 0xDB, 0xDC, 0xDD, 0xDE, 0xDF, 0xC1])
    _, linea = programa(b'10 A$="' + graf + b'"\r')
    ok &= caso("graficos entre comillas guardados como en el C64",
               linea == b'A$\xb2"' + bytes([0xA6, 0xB0, 0xBA, 0xDB, 0xDC,
                                             0xDD, 0xFF, 0xDF, 0xC1]) + b'"')
    _, linea = programa(b'10 A=' + bytes([0xDE]) + b'\r')
    ok &= caso("pi fuera de comillas se guarda como el token $FF",
               linea == b'A\xb2\xff')
    m = Maquina()
    m.teclear(b'PRINT' + bytes([0xDE]) + b'\r', 60_000_000)
    ok &= caso("PRINT pi -> 3.14159265",
               "3.14159265" in [l.strip() for l in m.pantalla()])
    m = Maquina()
    m.teclear(b'PRINTCHR$(255)CHR$(222)\r', 60_000_000)
    scr = [m.mem[0x0400 + i] for i in range(1000)]
    ok &= caso("CHR$(255) y CHR$(222) se imprimen como pi ($5E)",
               any(scr[f * 40:f * 40 + 2] == [0x5E, 0x5E] for f in range(25)))
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
