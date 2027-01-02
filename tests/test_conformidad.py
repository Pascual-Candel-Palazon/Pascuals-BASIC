"""KERNAL como el C64 en STOP, arranque en caliente, PAL, SID, XMAX, PRESS
PLAY y OPEN sin nombre (seccion 34 de CONTINUIDAD). Valores de un C64 de
serie medidos como caja negra (este arnes con la ROM original, y VICE):
- STOP ($FFE1) vuelve: Z=1 con RUN/STOP pulsada sola, Z=0 sin pulsar; no
  rompe el programa. UDTIM mantiene STKEY ($91): $7F con RUN/STOP, $FF sin.
- BRK y RUN/STOP+RESTORE: pantalla limpia, colores de arranque (borde y
  texto 14), READY, programa y variables intactos.
- Tras el arranque en una maquina PAL el temporizador A del CIA1 es $4025;
  IOINIT pone el volumen del SID ($D418) a 0.
- CINT pone XMAX (649) a 10; con POKE 649,0 el teclado no mete nada.
- RUN/STOP durante PRESS PLAY ON TAPE sale a READY (antes se colgaba).
- OPEN a un dispositivo serie sin nombre no toca el bus.
- STOP con RUN/STOP vacia el bufer de teclado y vuelve con A=0.
- LOAD"",8 y SAVE"",8 dan ?MISSING FILE NAME.
- CHR$(8) pone 657 a $80 y CHR$(9) a 0.
- DEL por CHROUT junta el resto de la linea con sus colores; la columna 39
  queda en blanco con el color actual.
"""
import sys
from arnes import Maquina

def caso(nombre, cond):
    print(("OK  " if cond else "FALLO ") + nombre)
    return cond

def irqs(m, n=3):
    for _ in range(n):
        m.irq()
        m.correr(20000)

def nmi(m):
    mp = m.mpu
    for v in ((mp.pc >> 8) & 255, mp.pc & 255, mp.p):
        m.mem[0x100 + mp.sp] = v
        mp.sp = (mp.sp - 1) & 255
    mp.p |= 4
    mp.pc = m.mem[0xFFFA] | (m.mem[0xFFFB] << 8)

def lineas(m):
    return [l.strip() for l in m.pantalla() if l.strip()]

def main():
    ok = True
    # STOP y STKEY
    t = set()
    m = Maquina(teclas_matriz=t)
    m.correr(3_000_000)
    irqs(m)
    m.subrutina(0xFFE1, 50000)
    ok &= caso("STOP sin pulsar: Z=0 y STKEY=$FF",
               not (m.mpu.p & 2) and m.mem[0x91] == 0xFF)
    t.add((7, 7))
    irqs(m)
    m.subrutina(0xFFE1, 50000)
    ok &= caso("STOP con RUN/STOP: vuelve con Z=1 y STKEY=$7F",
               m.mpu.pc == 0xC000 and (m.mpu.p & 2) and m.mem[0x91] == 0x7F)
    m.mem[0xC6] = 2
    m.subrutina(0xFFE1, 50000)
    ok &= caso("STOP con RUN/STOP: bufer vacio y A=0",
               m.mem[0xC6] == 0 and m.mpu.a == 0)
    t.clear()

    # arranque en caliente por BRK y por RUN/STOP+RESTORE
    for nombre in ("BRK", "RUN/STOP+RESTORE"):
        t = set()
        m = Maquina(teclas_matriz=t)
        m.teclear(b'10 PRINT"PROG"\rA=5\rPOKE53280,2:POKE646,5\r', 40_000_000)
        if nombre == "BRK":
            m.mem.write(0xC000, [0x00, 0x00])
            m.teclear(b'SYS49152\r', 30_000_000)
        else:
            t.add((7, 7))
            irqs(m)
            nmi(m)
            m.correr(2_000_000)
            t.clear()
            m.correr(8_000_000)
        limpia = lineas(m)[:1] == ["READY."]
        colores = (m.mem[0xD020] & 15, m.mem[0x286]) == (14, 14)
        m.teclear(b'LIST\rPRINTA\r', 30_000_000)
        v = lineas(m)
        ok &= caso("%s: pantalla limpia, colores 14/14, programa y A=5" % nombre,
                   limpia and colores and '10 PRINT"PROG"' in v and "5" in v)

    # PAL, SID y XMAX
    m = Maquina()
    escr = {}
    m.mem.subscribe_to_write([0xDC04, 0xDC05, 0xD418],
                             lambda a, v: escr.__setitem__(a, v) or v)
    m.correr(3_000_000)
    ok &= caso("arranque PAL: temporizador $4025, SID a volumen 0, XMAX=10",
               escr.get(0xDC04) == 0x25 and escr.get(0xDC05) == 0x40
               and escr.get(0xD418) == 0 and m.mem[0x289] == 10)
    t = set()
    m = Maquina(teclas_matriz=t)
    m.correr(3_000_000)
    m.mem[0x289] = 0
    m.mem.write(0xC000, [0x58, 0x4C, 0x01, 0xC0])      # CLI ; JMP $C001
    m.mpu.pc = 0xC000
    m.mem[0xC6] = 0
    t.add((1, 2))                                       # A
    m.correr(150_000)
    t.clear()
    m.correr(150_000)
    ok &= caso("POKE 649,0: el teclado no mete nada", m.mem[0xC6] == 0)

    # RUN/STOP en PRESS PLAY ON TAPE
    t = set()
    m = Maquina(teclas_matriz=t)
    m.correr(3_000_000)
    m.mem[0x01] |= 0x10                                 # PLAY sin pulsar
    m.teclear(b'LOAD\r', 15_000_000)
    espera = "PRESS PLAY ON TAPE" in lineas(m)
    t.add((7, 7))
    m.correr(3_000_000)
    t.clear()
    m.correr(6_000_000)
    ok &= caso("RUN/STOP en PRESS PLAY ON TAPE: BREAK y READY",
               espera and lineas(m)[-2:] == ["BREAK", "READY."])

    # OPEN serie sin nombre: nada por el bus
    m = Maquina()
    m.correr(3_000_000)
    bus = []
    m.mem.subscribe_to_write([0xDD00], lambda a, v: bus.append(v) or v)
    m.teclear(b'OPEN1,9:PRINTST\r', 30_000_000)
    ok &= caso("OPEN1,9 sin nombre: no toca el bus y ST=0",
               not bus and "0" in lineas(m))
    # LOAD"" y SAVE"" por el bus
    for orden in (b'LOAD"",8', b'SAVE"",8'):
        m = Maquina()
        m.teclear(orden + b'\r', 30_000_000)
        ok &= caso('%s -> ?MISSING FILE NAME' % orden.decode(),
                   "?MISSING FILE NAME  ERROR" in lineas(m))

    # CHR$(8) / CHR$(9)
    m = Maquina()
    m.teclear(b'PRINTCHR$(8);:A=PEEK(657):PRINTCHR$(9);:PRINT"V";A;PEEK(657)\r',
              40_000_000)
    ok &= caso("CHR$(8) -> 657=128, CHR$(9) -> 657=0", "V 128  0" in lineas(m))

    # DEL por CHROUT con colores
    m = Maquina()
    m.teclear(bytes([0x93]) + b'PRINT"' + bytes([0x1C]) + b'A' + bytes([0x1E])
              + b'B' + bytes([0x1F]) + b'C' + bytes([0x9E]) + b'D' + bytes([0x05])
              + b'E";CHR$(157);CHR$(157);CHR$(157);CHR$(20)\r', 40_000_000)
    car = [m.mem[0x400 + 80 + i] for i in range(5)]
    col = [m.mem[0xD800 + 80 + i] & 15 for i in range(4)]
    ok &= caso("DEL junta la linea con sus colores",
               car == [1, 3, 4, 5, 0x20] and col == [2, 6, 7, 1]
               and m.mem[0x400 + 80 + 39] == 0x20
               and m.mem[0xD800 + 80 + 39] & 15 == 1)
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
