; Lab 2, Task 2.2: EAX = 5ADh - EBX + 65o + 65d - 11110111b + 150
; Sample inputs: EBX = 50
; 32-bit program for MASM with the Irvine32 library (not EMU8086)

INCLUDE Irvine32.inc

.code
main proc
    mov ebx, 50
    mov eax, 5ADh
    sub eax, ebx
    add eax, 65o
    add eax, 65d
    sub eax, 11110111b
    add eax, 150
    call DumpRegs
    exit
main endp
end main
