; Lab 2, Task 1.1: EAX = 47 + 39 + 60 + 85 + 64 + 54o - 0Ah
; 32-bit program for MASM with the Irvine32 library (not EMU8086)

INCLUDE Irvine32.inc

.code
main proc
    mov eax, 47
    add eax, 39
    add eax, 60
    add eax, 85
    add eax, 64
    add eax, 54o
    sub eax, 0Ah
    call DumpRegs
    exit
main endp
end main
