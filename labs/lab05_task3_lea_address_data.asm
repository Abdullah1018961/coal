; Lab 5, Task 3: LEA gives an address, [SI] gives the data

.model small
.stack 100h

.data
    NUM1 dw 1234h
    NUM2 dw 5678h

.code
main proc
    mov ax, @data  ; set up the data segment
    mov ds, ax
    lea si, NUM1   ; SI = offset address of NUM1
    mov ax, [si]   ; AX = word at that address
    mov bx, NUM2   ; BX = value of NUM2
    xchg ax, bx    ; swap AX and BX
    mov ah, 4Ch
    int 21h
main endp
end main
