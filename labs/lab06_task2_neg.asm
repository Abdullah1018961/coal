; Lab 6, Task 2: two's-complement negation with NEG

.model small
.stack 100h

.code
main proc
    mov al, 0Ah  ; normal case (+10)
    neg al
    mov al, 00h  ; zero case
    neg al
    mov al, 80h  ; most negative value (-128)
    neg al
    mov ah, 4Ch
    int 21h
main endp
end main
