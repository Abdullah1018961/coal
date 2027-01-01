; Lab 4: BL = (a + b) - (a - b) + c + d in 8-bit registers

org 100h

.data
    a db 00010001b
    b db 00010000b
    c db 00110000b
    d db 01000000b

.code
start:
    mov al, a
    add al, b
    mov bl, a
    sub bl, b

    ; (a+b) - (a-b)
    sub al, bl

    ; + c
    add al, c

    ; + d
    add al, d
    mov bl, al
    mov ah, 4Ch
    int 21h
end start
