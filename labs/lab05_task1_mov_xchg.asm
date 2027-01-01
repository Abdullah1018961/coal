; Lab 5, Task 1: copy with MOV, swap with XCHG

.model small
.stack 100h

.code
main proc
    mov al, 25h  ; AL = 25h
    mov bl, 15h  ; BL = 15h
    mov cl, al   ; copy AL into CL
    xchg al, bl  ; swap AL and BL
    mov ah, 4Ch  ; return to DOS
    int 21h
main endp
end main
