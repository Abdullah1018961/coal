; Lab 8, Task 5: array sum as the procedure SUM_ARR

.model small
.stack 100h

.data
    ARR1   db 10,20,30,40,50,60,70,80
    ARR2   db 5,15,25,35,45,55,65,75
    TOTAL1 dw ?
    TOTAL2 dw ?

.code
main proc
    mov ax, @data
    mov ds, ax
    lea si, ARR1    ; first array
    mov cx, 8
    call SUM_ARR
    mov TOTAL1, ax  ; 0168h (360)
    lea si, ARR2    ; second array
    mov cx, 8
    call SUM_ARR
    mov TOTAL2, ax  ; 0140h (320)
    mov ah, 4Ch
    int 21h
main endp

; input : SI = array address, CX = count
; output: AX = sum
SUM_ARR proc
    xor ax, ax
    xor bx, bx
add_next:
    mov bl, [si]
    add ax, bx
    inc si
    loop add_next
    ret
SUM_ARR endp
end main
