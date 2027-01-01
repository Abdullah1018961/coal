; Lab 3: BX = (a + b) - (a - b) + c + d in 16-bit registers

org 100h

.data
    a db 11h
    b db 10h
    c db 30h
    d db 40h

.code
start:
    ; BX = 0 (Initialize)
    xor bx, bx

    ; (a + b) load karein
    mov al, a
    xor ah, ah
    mov bl, b
    xor bh, bh
    add ax, bx

    ; (a - b)
    mov cl, a
    xor ch, ch
    mov dl, b
    xor dh, dh
    sub cx, dx

    ; AX - CX
    sub ax, cx

    ; + c
    mov bl, c
    xor bh, bh
    add ax, bx

    ; + d
    mov bl, d
    xor bh, bh
    add ax, bx
    mov bx, ax
    mov ah, 4Ch
    int 21h
end start
