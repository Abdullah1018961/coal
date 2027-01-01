; Lab 7, Task 3: five addressing modes

.model small
.stack 100h

.data
    ARR db 10h, 20h, 30h, 40h, 50h, 60h

.code
main proc
    mov ax, @data
    mov ds, ax
    mov al, 05h       ; immediate
    mov ah, al        ; register
    mov cl, ARR       ; direct memory
    lea si, ARR       ; SI = offset of ARR
    mov dl, [si]      ; register-indirect
    mov dh, [si+03h]  ; indexed (4th element)
    mov ah, 4Ch
    int 21h
main endp
end main
