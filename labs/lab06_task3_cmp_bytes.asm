; Lab 6, Task 3: compare three pairs of bytes with CMP

.model small
.stack 100h

.code
main proc
    mov al, 25h
    mov bl, 25h
    cmp al, bl  ; equal
    mov bl, 20h
    cmp al, bl  ; AL above BL
    mov bl, 30h
    cmp al, bl  ; AL below BL
    mov ah, 4Ch
    int 21h
main endp
end main
