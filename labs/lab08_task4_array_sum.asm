; Lab 8, Task 4: sum of 8 bytes with LOOP

.model small
.stack 100h

.data
    ARR   db 10,20,30,40,50,60,70,80
    TOTAL dw ?

.code
main proc
    mov ax, @data
    mov ds, ax
    lea si, ARR    ; SI -> first element
    mov cx, 8      ; 8 elements
    xor ax, ax     ; sum = 0
    xor bx, bx     ; BH stays 0
again:
    mov bl, [si]   ; BX = current element
    add ax, bx
    inc si         ; next byte
    loop again     ; CX = CX - 1, repeat if not 0
    mov TOTAL, ax  ; TOTAL = 0168h (360)
    mov ah, 4Ch
    int 21h
main endp
end main
