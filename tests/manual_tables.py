"""Register tables copied from my lab manual (Labs 1 to 8).

Each row is one instruction and the values after it. "-" means the manual leaves the cell
empty, so it is not checked. TOP is the word on top of the stack. OFFSET is SI counted from
the start of the array, because the address of the array depends on the assembler.
"""

TABLES = {
    "lab01_register_tracing": """
        instruction  | AX   BX   CX   CF ZF SF OF
        mov ax, 47h  | 0047 -    -    -  -  -  -
        mov bx, 39h  | 0047 0039 -    -  -  -  -
        mov cx, 60h  | 0047 0039 0060 -  -  -  -
        add ax, bx   | 0080 0039 0060 0  0  0  0
        add ax, cx   | 00E0 0039 0060 0  0  0  0
        mov bx, 85h  | 00E0 0085 0060 0  0  0  0
        mov cx, 64h  | 00E0 0085 0064 0  0  0  0
        add ax, bx   | 0165 0085 0064 0  0  0  0
        add ax, cx   | 01C9 0085 0064 0  0  0  0
    """,
    "lab03_word_arithmetic": """
        instruction  | AX   BX   CX   DX   CF ZF SF OF
        xor bx, bx   | -    0000 -    -    0  1  0  0
        mov al, a    | 0011 0000 -    -    0  1  0  0
        xor ah, ah   | 0011 0000 -    -    0  1  0  0
        mov bl, b    | 0011 0010 -    -    0  1  0  0
        xor bh, bh   | 0011 0010 -    -    0  1  0  0
        add ax, bx   | 0021 0010 -    -    0  0  0  0
        mov cl, a    | 0021 0010 0011 -    0  0  0  0
        xor ch, ch   | 0021 0010 0011 -    0  1  0  0
        mov dl, b    | 0021 0010 0011 0010 0  1  0  0
        xor dh, dh   | 0021 0010 0011 0010 0  1  0  0
        sub cx, dx   | 0021 0010 0001 0010 0  0  0  0
        sub ax, cx   | 0020 0010 0001 0010 0  0  0  0
        mov bl, c    | 0020 0030 0001 0010 0  0  0  0
        xor bh, bh   | 0020 0030 0001 0010 0  1  0  0
        add ax, bx   | 0050 0030 0001 0010 0  0  0  0
        mov bl, d    | 0050 0040 0001 0010 0  0  0  0
        xor bh, bh   | 0050 0040 0001 0010 0  1  0  0
        add ax, bx   | 0090 0040 0001 0010 0  0  0  0
        mov bx, ax   | 0090 0090 0001 0010 0  0  0  0
    """,
    "lab04_byte_arithmetic": """
        instruction  | AL BL CF ZF SF OF PF
        mov al, a    | 11 -  -  -  -  -  -
        add al, b    | 21 -  0  0  0  0  1
        mov bl, a    | 21 11 0  0  0  0  1
        sub bl, b    | 21 01 0  0  0  0  0
        sub al, bl   | 20 01 0  0  0  0  0
        add al, c    | 50 01 0  0  0  0  1
        add al, d    | 90 01 0  0  1  1  1
        mov bl, al   | 90 90 0  0  1  1  1
    """,
    "lab05_task1_mov_xchg": """
        instruction  | AL BL CL
        mov al, 25h  | 25 -  -
        mov bl, 15h  | 25 15 -
        mov cl, al   | 25 15 25
        xchg al, bl  | 15 25 25
    """,
    "lab05_task2_add_sub_inc_dec": """
        instruction  | AL BL CF ZF SF OF
        mov al, 20h  | 20 -  -  -  -  -
        mov bl, 08h  | 20 08 -  -  -  -
        add al, bl   | 28 08 0  0  0  0
        sub al, 05h  | 23 08 0  0  0  0
        inc al       | 24 08 0  0  0  0
        dec bl       | 24 07 0  0  0  0
    """,
    "lab05_task3_lea_address_data": """
        instruction  | OFFSET AX   BX
        lea si, NUM1 | 0000   -    -
        mov ax, [si] | 0000   1234 -
        mov bx, NUM2 | 0000   1234 5678
        xchg ax, bx  | 0000   5678 1234
    """,
    "lab06_task1_word_arithmetic": """
        instruction   | AX   BX   CF ZF SF OF
        mov ax, 1234h | 1234 -    -  -  -  -
        mov bx, 0100h | 1234 0100 -  -  -  -
        add ax, bx    | 1334 0100 0  0  0  0
        sub ax, 0020h | 1314 0100 0  0  0  0
        inc ax        | 1315 0100 0  0  0  0
        dec bx        | 1315 00FF 0  0  0  0
    """,
    "lab06_task4_neg_cmp_words": """
        instruction   | AX   BX   CF ZF SF OF
        mov ax, 0010h | 0010 -    -  -  -  -
        mov bx, 0005h | 0010 0005 -  -  -  -
        add ax, bx    | 0015 0005 0  0  0  0
        sub ax, 0003h | 0012 0005 0  0  0  0
        neg bx        | 0012 FFFB 1  0  1  0
        cmp ax, bx    | 0012 FFFB 1  0  0  0
    """,
    "lab07_task1_add_store": """
        instruction    | AL BL CF ZF SF OF
        mov al, NUM1   | 25 -  -  -  -  -
        mov bl, NUM2   | 25 15 -  -  -  -
        add al, bl     | 3A 15 0  0  0  0
        mov RESULT, al | 3A 15 0  0  0  0
    """,
    "lab07_task2_swap_halves": """
        instruction   | AX   BX   CL
        mov ax, 1234h | 1234 -    -
        mov bx, 5678h | 1234 5678 -
        mov cl, al    | 1234 5678 34
        mov al, bl    | 1278 5678 34
        mov bl, cl    | 1278 5634 34
    """,
    "lab07_task4_byte_array": """
        instruction   | OFFSET AL BL CL DL
        lea si, MARKS | 0000   -  -  -  -
        mov al, [si]  | 0000   0C -  -  -
        inc si        | 0001   0C -  -  -
        mov bl, [si]  | 0001   0C 18 -  -
        inc si        | 0002   0C 18 -  -
        mov cl, [si]  | 0002   0C 18 24 -
        inc si        | 0003   0C 18 24 -
        mov dl, [si]  | 0003   0C 18 24 30
    """,
    "lab07_task5_word_array": """
        instruction   | OFFSET AX   BX   CF ZF SF OF
        lea si, WARR  | 0000   -    -    -  -  -  -
        mov ax, [si]  | 0000   1000 -    -  -  -  -
        add si, 2     | 0002   1000 -    0  0  0  0
        add si, 2     | 0004   1000 -    0  0  0  0
        mov bx, [si]  | 0004   1000 3000 0  0  0  0
        add ax, bx    | 0004   4000 3000 0  0  0  0
        mov TOTAL, ax | 0004   4000 3000 0  0  0  0
    """,
    "lab08_task1_push_pop": """
        instruction   | SP   AX   BX   CX   DX   TOP
        mov ax, 1234h | 0100 1234 -    -    -    -
        mov bx, 5678h | 0100 1234 5678 -    -    -
        push ax       | 00FE 1234 5678 -    -    1234
        push bx       | 00FC 1234 5678 -    -    5678
        pop cx        | 00FE 1234 5678 5678 -    1234
        pop dx        | 0100 1234 5678 5678 1234 -
    """,
    "lab08_task2_stack_swap": """
        instruction   | SP   AX   BX   TOP
        mov ax, 1111h | 0100 1111 -    -
        mov bx, 2222h | 0100 1111 2222 -
        push ax       | 00FE 1111 2222 1111
        push bx       | 00FC 1111 2222 2222
        pop ax        | 00FE 2222 2222 1111
        pop bx        | 0100 2222 1111 -
    """,
    "lab08_task3_add_two_proc": """
        instruction   | SP   AX   BX   TOP
        mov ax, 0005h | 0100 0005 -    -
        mov bx, 0007h | 0100 0005 0007 -
        call ADD_TWO  | 00FE 0005 0007 0009
        add ax, bx    | 00FE 000C 0007 0009
        ret           | 0100 000C 0007 -
        mov ax, 0020h | 0100 0020 0007 -
        mov bx, 0015h | 0100 0020 0015 -
        call ADD_TWO  | 00FE 0020 0015 0012
        add ax, bx    | 00FE 0035 0015 0012
        ret           | 0100 0035 0015 -
    """,
}

# Lab 2: file, result register, printed hexadecimal value, printed decimal value.
LAB2_RESULTS = [
    ("lab02_task1_1", "EAX", 0x00000149, 329),
    ("lab02_task1_2", "EAX", 0x00000039, 57),
    ("lab02_task1_3", "EAX", 0x00001FCE, 8142),
    ("lab02_task1_4", "EAX", 0xFFFFF513, -2797),
    ("lab02_task2_1", "EDX", 0x000000A1, 161),
    ("lab02_task2_2", "EAX", 0x00000590, 1424),
    ("lab02_task2_3", "EBX", 0x0000055B, 1371),
    ("lab02_task2_4", "ECX", 0x00000CD6, 3286),
]
