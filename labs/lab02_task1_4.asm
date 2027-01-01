; Lab 2, Task 1.4: EAX = 10001101b - D83h + 385 + 10 + 1111101b - 0Eh + 0Fh
; 32-bit program for MASM with the Irvine32 library (not EMU8086)

INCLUDE Irvine32.inc

.code
main proc
    mov eax, 10001101b
    sub eax, 0D83h
    add eax, 385
    add eax, 10
    add eax, 1111101b
    sub eax, 0Eh
    add eax, 0Fh
    call DumpRegs
    exit
main endp
end main
