; Lab 8, Task 1: trace PUSH and POP

.model small
.stack 100h

.code
main proc
    mov ax, 1234h
    mov bx, 5678h
    push ax
    push bx
    pop cx  ; CX = 5678h (last in, first out)
    pop dx  ; DX = 1234h
    mov ah, 4Ch
    int 21h
main endp
end main
