; =====================================================================
;  COAL - Complex Engineering Problem (CEP)
;  Project 3 : Smart Parking Fee Calculator
;  Student   : Abdullah Haider   Roll No: 2025(S)-CYS-69   Section: B
;  Tool      : EMU8086          Language: 8086 Assembly
; ---------------------------------------------------------------------
;  Formula:
;     Duration    = Exit time - Entry time            (hours)
;     Parking fee = Duration  x Hourly rate           (Rs)
;     Final fee   = Parking fee + Additional charges  (Rs)
;
;  Sample input : Entry = 9, Exit = 14, Rate = Rs 50/hr, Extra = Rs 100
;  Expected     : Duration = 5, Parking fee = 250, Final fee = 350
;
;  How to check in EMU8086: press "Single Step" (F8) and watch the
;  register window (AX, BX, SI) and the flags window (CF ZF SF OF)
;  after each instruction marked "<-- SCREENSHOT".
; =====================================================================

.model small
.stack 100h

.data
    ; ---------- Inputs ----------
    entry_time      db 9            ; 8-bit : hours 0-23 fit in one byte
    exit_time       db 14           ; 8-bit
    hourly_rate     db 50           ; 8-bit : Rs 50 per hour
    extra_charges   dw 100          ; 16-bit: Rs 100 (security/service charge)

    ; ---------- Outputs (check these in the memory window) ----------
    duration        db ?            ; 8-bit : parking hours
    parking_fee     dw ?            ; 16-bit: MUL result can exceed 255
    final_fee       dw ?            ; 16-bit: total payable amount
    vehicle_count   db 0            ; 8-bit : vehicles billed so far

.code
start:
    mov ax, @data                   ; load data segment address
    mov ds, ax                      ; DS -> our variables

; =====================================================================
;  MAIN CALCULATION  (also Test 1: Normal arithmetic)
; =====================================================================

    ; Step 1: Duration = Exit - Entry
    mov al, exit_time               ; DIRECT addressing      AL = 14 (0Eh)
    mov bl, entry_time              ; DIRECT addressing      BL = 9  (09h)
    sub al, bl                      ; REGISTER addressing    AL = 5  (05h)
    mov duration, al                ; store duration in memory

    ; Step 2: Parking fee = Duration x Rate
    mov bl, hourly_rate             ; BL = 50 (32h)
    mul bl                          ; AX = AL x BL = 5 x 50 = 250 (00FAh)
                                    ; 8-bit x 8-bit gives a 16-bit result in AX
    mov parking_fee, ax             ; store 250

    ; Step 3: Final fee = Parking fee + Additional charges
    mov si, offset extra_charges    ; SI points to extra_charges
    add ax, [si]                    ; REGISTER INDIRECT addressing
                                    ; AX = 250 + 100 = 350 (015Eh)   <-- SCREENSHOT (Test 1)
                                    ; Flags: CF=0 ZF=0 SF=0 OF=0
    mov final_fee, ax               ; store final fee = 350

    ; Step 4: Count this vehicle
    inc vehicle_count               ; vehicle_count = 1

; =====================================================================
;  TEST 2: Addition resulting in Carry Flag (CF)
;  Two charges of Rs 200 and Rs 100 added in an 8-bit register.
;  300 does not fit in 8 bits (max 255), so a carry is produced.
;  This is WHY the fee is stored in 16-bit AX in the main program.
; =====================================================================
    mov ax, 0                       ; clear AX so AH=00 in the screenshots
    mov al, 200                    ; IMMEDIATE addressing   AL = C8h
    add al, 100                     ; AL = 200 + 100 = 300 -> 300-256 = 44 (2Ch)
                                    ; <-- SCREENSHOT (Test 2)
                                    ; Flags: CF=1 ZF=0 SF=0 OF=0

; =====================================================================
;  TEST 3: Signed arithmetic resulting in Overflow Flag (OF)
;  Signed 8-bit range is -128 to +127.  +100 + +50 = +150 is out of
;  range, so the result wraps to a negative number (96h = -106).
; =====================================================================
    mov al, 100                     ; AL = +100 (64h)
    add al, 50                      ; AL = 96h (unsigned 150 / signed -106)
                                    ; <-- SCREENSHOT (Test 3)
                                    ; Flags: CF=0 ZF=0 SF=1 OF=1

; =====================================================================
;  TEST 4: Arithmetic resulting in Zero Flag (ZF)  [Boundary case]
;  Vehicle enters and exits in the same hour -> duration = 0.
; =====================================================================
    mov al, 10                      ; entry = 10
    mov bl, 10                      ; exit  = 10
    sub bl, al                      ; BL = 10 - 10 = 0
                                    ; <-- SCREENSHOT (Test 4)
                                    ; Flags: CF=0 ZF=1 SF=0 OF=0

; =====================================================================
;  TEST 5: Boundary case - exit time earlier than entry (overnight)
;  Entry = 22, Exit = 2.  2 - 22 needs a borrow, so CF=1.
;  Unsigned result 236 (ECh) is meaningless; signed it is -20.
;  Shows why exit must be >= entry for this simple program.
; =====================================================================
    mov al, 2                       ; exit  = 2
    mov bl, 22                      ; entry = 22
    sub al, bl                      ; AL = ECh (unsigned 236 / signed -20)
                                    ; <-- SCREENSHOT (Test 5)
                                    ; Flags: CF=1 ZF=0 SF=1 OF=0

; =====================================================================
;  Bring the main result into DX so it is visible at the end
;  (AX can't be used here because AH is needed for the exit call)
; =====================================================================
    mov dx, final_fee               ; DX = 015Eh = 350  (final parking fee)
    dec vehicle_count               ; reset counter for next run (DEC demo)

    mov ah, 4Ch                     ; DOS: terminate program
    int 21h

end start
