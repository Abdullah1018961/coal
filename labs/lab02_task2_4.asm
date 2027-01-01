; Lab 2, Task 2.4: ECX = 110010101101b + 45h - 73o + EBX - ECX + 1
; Sample inputs: EBX = 50, ECX = 20
; 32-bit program for MASM with the Irvine32 library (not EMU8086)

INCLUDE Irvine32.inc

.code
main proc
    mov ebx, 50
    mov ecx, 20
    mov edx, ecx  ; save old ecx
    mov ecx, 110010101101b
    add ecx, 45h
    sub ecx, 73o
    add ecx, ebx
    sub ecx, edx
    add ecx, 1
    call DumpRegs
    exit
main endp
end main
