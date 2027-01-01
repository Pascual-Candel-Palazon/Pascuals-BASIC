"""Sentido de los ficheros en CHKIN/CHKOUT y errores de canal en el BASIC.
Valores de un C64 de serie medidos en VICE como caja negra (seccion 32 de
CONTINUIDAD):
- CHKIN ($FFC6): cinta abierta para escribir (secundaria <> 0) -> C=1, A=6
  (NOT INPUT FILE). Teclado, pantalla y cinta de lectura: sin error.
- CHKOUT ($FFC9): teclado, o cinta abierta para leer (secundaria 0) ->
  C=1, A=7 (NOT OUTPUT FILE). Pantalla y cinta de escritura: sin error.
- Sin error, Y se conserva; el dispositivo queda en 153 (entrada) o 154
  (salida). Con error, 153/154 no cambian.
- PRINT#, CMD, INPUT# y GET# dan el mensaje del error: antes lo
  ignoraban (PRINT#5 sin OPEN5 escribia en pantalla).
Las entradas de la tabla de ficheros se ponen a mano para no necesitar una
cinta: fichero 1 en el dispositivo y con la secundaria de cada caso.
"""
import sys
from arnes import Maquina

def caso(nombre, cond):
    print(("OK  " if cond else "FALLO ") + nombre)
    return cond

# (rutina, dispositivo, secundaria, error esperado o 0)
CASOS = (
    ("CHKIN", 0xFFC6, 0, 0, 0),
    ("CHKIN", 0xFFC6, 1, 0, 0),
    ("CHKIN", 0xFFC6, 1, 1, 6),
    ("CHKIN", 0xFFC6, 1, 2, 6),
    ("CHKIN", 0xFFC6, 3, 0, 0),
    ("CHKOUT", 0xFFC9, 0, 0, 7),
    ("CHKOUT", 0xFFC9, 1, 0, 7),
    ("CHKOUT", 0xFFC9, 1, 1, 0),
    ("CHKOUT", 0xFFC9, 1, 2, 0),
    ("CHKOUT", 0xFFC9, 3, 0, 0),
)

def main():
    ok = True
    mq = Maquina()
    mq.teclear(b"\r", 10_000_000)
    for nombre, dire, dev, sa, err in CASOS:
        mq.mem[0x98] = 1                      # un fichero abierto
        mq.mem[0x0259] = 1                    # fichero logico 1
        mq.mem[0x0263] = dev
        mq.mem[0x026D] = sa
        mq.mem[0x99] = 0
        mq.mem[0x9A] = 3
        mq.mpu.x = 1
        mq.mpu.y = 0x4D
        mq.subrutina(dire)
        c = mq.mpu.p & 1
        destino = 0x99 if dire == 0xFFC6 else 0x9A
        if err:
            cond = c and mq.mpu.a == err and mq.mem[0x99] == 0 \
                and mq.mem[0x9A] == 3
            txt = "C=1, A=%d, 153/154 sin tocar" % err
        else:
            cond = not c and mq.mpu.y == 0x4D and mq.mpu.x == 1 \
                and mq.mem[destino] == dev
            txt = "C=0, X=1, Y conservada, %d=%d" % (destino, dev)
        ok &= caso("%s dispositivo %d secundaria %d: %s"
                   % (nombre, dev, sa, txt), cond)
        mq.mem[0x98] = 0
        mq.subrutina(0xFFCC)                  # CLRCHN

    for orden, msg in ((b"PRINT#5,\"X\"", "?FILE NOT OPEN  ERROR"),
                       (b"CMD5", "?FILE NOT OPEN  ERROR"),
                       (b"10 INPUT#5,A$\rRUN", "?FILE NOT OPEN  ERROR IN 10"),
                       (b"10 GET#5,A$\rRUN", "?FILE NOT OPEN  ERROR IN 10"),
                       (b"OPEN1,0:PRINT#1,\"X\"", "?NOT OUTPUT FILE  ERROR"),
                       (b"OPEN1,0:CMD1", "?NOT OUTPUT FILE  ERROR")):
        mq = Maquina()
        mq.teclear(orden + b"\r", 60_000_000)
        v = [l.rstrip() for l in mq.pantalla()]
        ok &= caso("%s -> %s" % (orden.decode().replace("\r", " / "), msg),
                   msg in v and "X" not in v)
    mq = Maquina()
    mq.teclear(b"OPEN3,3:PRINT#3,\"Q\":CLOSE3\r", 60_000_000)
    v = [l.rstrip() for l in mq.pantalla()]
    ok &= caso("PRINT#3 a la pantalla sigue funcionando", "Q" in v)
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
