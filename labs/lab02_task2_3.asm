; Lab 2, Task 2.3: EBX = 5ADh - EAX + 65d + 73o - 11100101b + 7Bh
; Sample inputs: EAX = 100
; 32-bit program for MASM with the Irvine32 library (not EMU8086)

INCLUDE Irvine32.inc

.code
main proc
    mov eax, 100
    mov ebx, 5ADh
    sub ebx, eax
    add ebx, 65d
    add ebx, 73o
    sub ebx, 11100101b
    add ebx, 7Bh
    call DumpRegs
    exit
main endp
end main
