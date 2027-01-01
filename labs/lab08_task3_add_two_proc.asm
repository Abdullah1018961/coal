; Lab 8, Task 3: procedure ADD_TWO, called twice

.model small
.stack 100h

.code
main proc
    mov ax, 0005h  ; first call
    mov bx, 0007h
    call ADD_TWO   ; AX = 000Ch
    mov ax, 0020h  ; second call
    mov bx, 0015h
    call ADD_TWO   ; AX = 0035h
    mov ah, 4Ch
    int 21h
main endp

ADD_TWO proc
    add ax, bx     ; AX = AX + BX
    ret
ADD_TWO endp
end main
