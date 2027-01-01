; Lab 7, Task 2: swap AL and BL with MOV only

.model small
.stack 100h

.code
main proc
    mov ax, 1234h
    mov bx, 5678h
    mov cl, al  ; save AL in CL
    mov al, bl  ; AL = old BL
    mov bl, cl  ; BL = old AL
    mov ah, 4Ch
    int 21h
main endp
end main
