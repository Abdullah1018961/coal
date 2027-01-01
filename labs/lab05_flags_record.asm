; Lab 5, Section 7: flags after ADD, SUB, INC and DEC

.model small
.stack 100h

.code
main proc
    mov al, 05h
    mov bl, 03h
    add al, bl  ; 05h + 03h = 08h
    mov al, 08h
    mov bl, 08h
    sub al, bl  ; 08h - 08h = 00h
    mov al, 0FFh
    inc al      ; FFh -> 00h
    mov al, 00h
    dec al      ; 00h -> FFh
    mov ah, 4Ch
    int 21h
main endp
end main
