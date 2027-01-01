; Lab 2, Task 2.1: EDX = EAX + 1 + EBX - ECX + 0Ah - 65o + 73d
; Sample inputs: EAX = 100, EBX = 50, ECX = 20
; 32-bit program for MASM with the Irvine32 library (not EMU8086)

INCLUDE Irvine32.inc

.code
main proc
    mov eax, 100
    mov ebx, 50
    mov ecx, 20
    mov edx, eax
    add edx, 1
    add edx, ebx
    sub edx, ecx
    add edx, 0Ah
    sub edx, 65o
    add edx, 73d
    call DumpRegs
    exit
main endp
end main
