; Lab 6, Task 5: put the larger of two unsigned words in CX

.model small
.stack 100h

.data
    NUM1 dw 0040h  ; change for each test
    NUM2 dw 0030h

.code
main proc
    mov ax, @data
    mov ds, ax
    mov ax, NUM1
    mov bx, NUM2
    mov cx, ax     ; assume NUM1 is the larger one
    cmp ax, bx
    jae done       ; NUM1 >= NUM2: keep it
    mov cx, bx     ; otherwise NUM2 is larger
done:
    mov ah, 4Ch
    int 21h
main endp
end main
