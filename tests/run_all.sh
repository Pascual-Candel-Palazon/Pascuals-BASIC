#!/bin/sh
# Corre toda la bateria de tests. Requiere ../build (./build.sh) o ../bin.
set -e
for t in test_humo.py test_teclado.py test_basic.py test_editor.py test_stop.py test_color.py test_modes.py test_keymods.py test_ctrlcodes.py test_case.py test_vectores.py test_iec_fase1.py test_iec_fase2a.py test_iec_fase3parse.py test_buffer828.py test_cinta.py test_cinta_datos.py test_canonicas.py test_variables.py test_zp_basic.py test_entradas.py test_formato.py test_repeticion.py test_pagina648.py test_canales.py test_sentido.py test_read_rnd.py test_graficos.py test_conformidad.py test_finlinea.py test_sysregs.py test_load_secundaria.py test_dc00.py test_huella.py test_chargen.py; do
    echo "=== $t ==="
    python3 "$t"
done
echo "=== TODO EN VERDE ==="
