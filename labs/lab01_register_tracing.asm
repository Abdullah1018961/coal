; Lab 1, Task 3: load five numbers, add them and trace the registers

.model small
.stack 100h

.code
main proc
    mov ax, 47h
    mov bx, 39h
    mov cx, 60h
    add ax, bx
    add ax, cx
    mov bx, 85h
    mov cx, 64h
    add ax, bx
    add ax, cx
    mov ah, 4Ch  ; return to DOS
    int 21h
main endp
end main
