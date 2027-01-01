; Small stand-in for the Irvine32 library, used only by tools/run8086.py.
; It is NOT the real library. In Visual Studio, use the real Irvine32.inc.
;   DumpRegs -> interrupt 0F1h, where the runner saves the registers
;   exit     -> interrupt 0F2h, where the runner stops

.386
.model flat, stdcall

exit equ <int 0F2h>

.code
    jmp main            ; the runner starts here, at offset 0
DumpRegs proc
    int 0F1h
    ret
DumpRegs endp
