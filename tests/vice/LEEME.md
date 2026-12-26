# Pruebas en VICE

Pruebas de extremo a extremo en el emulador VICE (x64sc), con un C64 completo
que arranca con las ROMs de este repositorio (`bin/`). No usan ninguna ROM
propietaria.

- `test_bus_vice.py`: bus serie (IEC) contra una unidad 1541 en modo true
  drive: canal 15, PRINT#/INPUT#/GET#, fin de linea de PRINT#, tiempos de
  lectura, SAVE/VERIFY/LOAD, directorio, FILE NOT FOUND, DEVICE NOT PRESENT,
  LOAD encadenado desde un programa, comodines y ordenes del canal 15 (S0:,
  R0:) por el nombre de OPEN y por PRINT#15.
- `vice_c64.py`, `vice_monitor.py`: arnes (teclea por el bufer de teclado,
  lee pantalla y RAM por el monitor binario de VICE).

`dos1541_libre.bin` es la ROM libre de la 1541 del proyecto hermano
[Pascual_DOS-1541](https://github.com/Pascual-Candel-Palazon/Pascual_DOS-1541)
(mismo autor, licencia MIT), copiada tal cual para que la prueba no dependa de
la red. Version del 26 dic 2026 (LISTEN/TALK para otra unidad y numero de
unidad por los puentes). SHA-256:

    39bd65940ea129491bdd1ef005510654061f62c8d647796bc65cceb175244590

Se puede probar con otra ROM de unidad con `DOS1541_ROM=<fichero>`, y con
otras ROMs del C64 con `PB_BIN=<carpeta>` (kernal_c64.bin, basic_c64.bin,
chargen.bin).

Requisitos: `x64sc`, `c1541` (VICE) y `xvfb-run`. Ejecutar con
`sh tests/run_vice.sh` desde la raiz del repositorio.
