; Lab 2, Task 1.3: EAX = 101110b + 50Ah + 6710d + 1010001b + 0Fh
; 32-bit program for MASM with the Irvine32 library (not EMU8086)

INCLUDE Irvine32.inc

.code
main proc
    mov eax, 101110b
    add eax, 50Ah
    add eax, 6710d
    add eax, 1010001b
    add eax, 0Fh
    call DumpRegs
    exit
main endp
end main
