; Lab 7, Task 5: add two elements of a word array

.model small
.stack 100h

.data
    WARR  dw 1000h, 2000h, 3000h
    TOTAL dw ?

.code
main proc
    mov ax, @data
    mov ds, ax
    lea si, WARR   ; SI -> first word
    mov ax, [si]   ; AX = 1000h
    add si, 2      ; SI -> second word
    add si, 2      ; SI -> third word
    mov bx, [si]   ; BX = 3000h
    add ax, bx     ; AX = 4000h
    mov TOTAL, ax  ; store the sum
    mov ah, 4Ch
    int 21h
main endp
end main
