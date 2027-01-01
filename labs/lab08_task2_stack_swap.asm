; Lab 8, Task 2: swap two registers with the stack

.model small
.stack 100h

.code
main proc
    mov ax, 1111h
    mov bx, 2222h
    push ax  ; stack: 1111h
    push bx  ; stack: 2222h, 1111h
    pop ax   ; AX = 2222h
    pop bx   ; BX = 1111h
    mov ah, 4Ch
    int 21h
main endp
end main
