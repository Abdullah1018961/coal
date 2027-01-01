; Lab 6, Task 4: 16-bit arithmetic, NEG and CMP

.model small
.stack 100h

.code
main proc
    mov ax, 0010h
    mov bx, 0005h
    add ax, bx     ; AX = 0015h
    sub ax, 0003h  ; AX = 0012h
    neg bx         ; BX = FFFBh (-5)
    cmp ax, bx     ; only the flags change
    mov ah, 4Ch
    int 21h
main endp
end main
