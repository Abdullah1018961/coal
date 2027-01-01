; Lab 7, Task 4: read a byte array with INC SI

.model small
.stack 100h

.data
    MARKS db 12, 24, 36, 48

.code
main proc
    mov ax, @data
    mov ds, ax
    lea si, MARKS  ; SI -> first element
    mov al, [si]   ; AL = 12
    inc si
    mov bl, [si]   ; BL = 24
    inc si
    mov cl, [si]   ; CL = 36
    inc si
    mov dl, [si]   ; DL = 48
    mov ah, 4Ch
    int 21h
main endp
end main
