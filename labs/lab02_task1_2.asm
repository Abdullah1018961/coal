; Lab 2, Task 1.2: EAX = 30 - 9 + 186 - 150
; 32-bit program for MASM with the Irvine32 library (not EMU8086)

INCLUDE Irvine32.inc

.code
main proc
    mov eax, 30
    sub eax, 9
    add eax, 186
    sub eax, 150
    call DumpRegs
    exit
main endp
end main
