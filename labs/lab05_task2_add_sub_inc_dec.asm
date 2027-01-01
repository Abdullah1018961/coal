; Lab 5, Task 2: 8-bit ADD, SUB, INC and DEC

.model small
.stack 100h

.code
main proc
    mov al, 20h
    mov bl, 08h
    add al, bl   ; AL = 20h + 08h = 28h
    sub al, 05h  ; AL = 28h - 05h = 23h
    inc al       ; AL = 24h
    dec bl       ; BL = 07h
    mov ah, 4Ch
    int 21h
main endp
end main
