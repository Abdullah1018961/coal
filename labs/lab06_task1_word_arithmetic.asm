; Lab 6, Task 1: 16-bit ADD, SUB, INC and DEC

.model small
.stack 100h

.code
main proc
    mov ax, 1234h
    mov bx, 0100h
    add ax, bx     ; AX = 1334h
    sub ax, 0020h  ; AX = 1314h
    inc ax         ; AX = 1315h
    dec bx         ; BX = 00FFh
    mov ah, 4Ch
    int 21h
main endp
end main
