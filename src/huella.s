; Huella fija de las ROMs (issue #4): permite a un emulador reconocer
; cualquier version de estas ROMs con una sola entrada por ROM y leer la
; version. Formato estable, documentado en el README:
;
;   BASIC  $BFE9 (offset $1FE9 en basic_c64.bin):  "PBAS", version ASCII, $00
;   KERNAL $FFF6 (offset $1FF6 en kernal_c64.bin): "PKRN"
;
; Los tres primeros bytes difieren entre las dos ROMs ("PBA" / "PKR").
; El KERNAL no lleva version: solo quedan 4 bytes libres seguidos, y los
; dos ROMs se publican juntos, asi que la version es la del BASIC.
; Ningun codigo lee ni salta a estos bytes. La guarda de solapes de
; c64_build.py aborta el build si el codigo crece encima de ellos.
;
; VERSION: fecha de la publicacion, AAAA.MM.DD, a mano en cada release
; (maximo 18 caracteres). No es el hash del commit: el binario va dentro
; del commit y el build debe ser reproducible.

.define HUELLA_VERSION "2026.12.29"

.org $BFE9
        .byte "PBAS"
        .byte HUELLA_VERSION
        .byte 0
        .assert * <= $C000, error, "huella del BASIC: version demasiado larga"

.org $FFF6
        .byte "PKRN"
