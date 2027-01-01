; Lab 7, Task 1: add two bytes and store the result in memory

.model small
.stack 100h

.data
    NUM1   db 25h
    NUM2   db 15h
    RESULT db ?

.code
main proc
    mov ax, @data   ; initialise DS
    mov ds, ax
    mov al, NUM1    ; AL = 25h
    mov bl, NUM2    ; BL = 15h
    add al, bl      ; AL = 3Ah
    mov RESULT, al  ; store in memory
    mov ah, 4Ch
    int 21h
main endp
end main
