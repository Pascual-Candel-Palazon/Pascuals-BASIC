"""LOAD en modo directo con secundaria 0 y distinta de 0 (issue #1).

Un C64 de serie, tras LOAD"X",8,1 en modo directo, deja 45/46 (VARTAB) al
final del programa cargado, igual que con LOAD"X",8: 3024 con el programa
de la issue, medido en VICE como caja negra (nivel B). Aqui el LOAD se
intercepta en ILOAD ($0330), que devuelve X/Y = fin+1 como KLOAD.
"""
import sys
from arnes import Maquina

PROGRAMA = b'10 A=5:B=7:PRINT"R";A*B\r'

def caso(nombre, cond):
    print(("OK  " if cond else "FALLO ") + nombre)
    return cond

def cargar(sufijo):
    """Teclea PROGRAMA, lo borra con NEW, lo repone como si llegara de la
    unidad 8 y teclea LOAD"P",8<sufijo> y RUN. Devuelve (fin, VARTAB, pantalla)."""
    mq = Maquina()
    mq.teclear(PROGRAMA, 25_000_000)
    fin = mq.mem[0x2D] | (mq.mem[0x2E] << 8)
    cuerpo = list(mq.mem[0x0801:fin])
    mq.teclear(b"NEW\r", 6_000_000)
    mq.mem.write(0x0801, cuerpo)
    # ILOAD de prueba en $C100: LDX #<fin, LDY #>fin, CLC, RTS
    mq.mem.write(0xC100, [0xA2, fin & 0xFF, 0xA0, fin >> 8, 0x18, 0x60])
    mq.mem.write(0x0330, [0x00, 0xC1])
    mq.teclear(b'LOAD"P",8' + sufijo + b"\rRUN\r", 40_000_000)
    vartab = mq.mem[0x2D] | (mq.mem[0x2E] << 8)
    return fin, vartab, mq.pantalla()

def main():
    ok = True
    for sufijo in (b"", b",1"):
        nombre = 'LOAD"P",8' + sufijo.decode()
        fin, vartab, pant = cargar(sufijo)
        ok &= caso(nombre + ": 45/46 al final del programa", vartab == fin)
        ok &= caso(nombre + ": RUN imprime R 35", "R 35" in pant)
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
