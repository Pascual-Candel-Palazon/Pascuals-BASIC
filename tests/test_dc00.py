"""Puerto A del CIA1 ($DC00) tras STOP y en reposo (issue #2).

Medido en VICE en un C64 de serie como caja negra (nivel B): tras
STA $DC00 con 255 y JSR $FFE1, $DC00 sigue en 255; en reposo lee 127; y
POKE56320,255:J=PEEK(56320) da 255. Un programa BASIC lee asi el joystick
del puerto 2: si $DC00 queda a 0, lo lee todo pulsado.
"""
import sys
from arnes import Maquina

def caso(nombre, cond):
    print(("OK  " if cond else "FALLO ") + nombre)
    return cond

def main():
    ok = True

    mq = Maquina()
    mq.teclear(b"", 3_000_000)
    ok &= caso("$DC00 en reposo = 127", mq.mem[0xDC00] == 0x7F)

    mq.mem.write(0xDC00, [0xFF])
    vuelve = mq.subrutina(0xFFE1)
    ok &= caso("STOP sin tecla vuelve", vuelve)
    ok &= caso("STOP no cambia $DC00", mq.mem[0xDC00] == 0xFF)
    ok &= caso("STOP sin tecla devuelve Z=0", not (mq.mpu.p & 0x02))

    mq.teclear(b'10 POKE56320,255:J=PEEK(56320):PRINT"J";J AND 31\rRUN\r',
               40_000_000)
    ok &= caso("POKE/PEEK de 56320 sin joystick: J AND 31 = 31",
               "J 31" in mq.pantalla())
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
