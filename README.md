# COAL Lab: 8086 Assembly Programs

My 8086 assembly work for the Computer Organization and Assembly Language lab: a parking fee calculator (the CEP project) and 30 small programs from Labs 1 to 8.

[![CI](https://github.com/Abdullah1018961/coal/actions/workflows/ci.yml/badge.svg)](https://github.com/Abdullah1018961/coal/actions/workflows/ci.yml)
![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-4f46e5)
[![License: MIT](https://img.shields.io/badge/license-MIT-0f766e)](LICENSE)

![Fee calculation and flag tests of the parking program](assets/parking_fee_trace.png)

The picture is drawn from a real run of [`cep/parking_fee.asm`](cep/parking_fee.asm). A small Python tool assembles each program, runs it in an emulated CPU and compares the registers and flags with the tables in my lab manual.

## CEP project: Smart Parking Fee Calculator

```text
Duration    = Exit time - Entry time            14 - 9    = 5 hours
Parking fee = Duration x Hourly rate            5 x 50    = Rs 250
Final fee   = Parking fee + Additional charges  250 + 100 = Rs 350
```

The same program then runs four short experiments to show when each flag is set.

| Test | Instruction | Result | CF | ZF | SF | OF | Why |
|---|---|---|---:|---:|---:|---:|---|
| 1. Normal | `add ax, [si]` | AX = 015Eh (350) | 0 | 0 | 0 | 0 | 350 fits in 16 bits |
| 2. Carry | `add al, 100` | AL = 2Ch (44) | 1 | 0 | 0 | 0 | 200 + 100 is more than 255 |
| 3. Signed overflow | `add al, 50` | AL = 96h (-106 signed) | 0 | 0 | 1 | 1 | 100 + 50 is more than +127 |
| 4. Zero | `sub bl, al` | BL = 00h | 0 | 1 | 0 | 0 | 10 - 10 = 0 |
| 5. Exit before entry | `sub al, bl` | AL = ECh (-20 signed) | 1 | 0 | 1 | 0 | 2 - 22 needs a borrow |

All five rows match the table in my CEP report.

**Design choices**

- The fee is kept in 16-bit AX, because `mul bl` puts its result there and 350 does not fit in 8 bits.
- The program uses four addressing modes: immediate, register, direct and register indirect.
- The last step copies the fee to DX, because the DOS exit call needs AH.

## Lab programs

| Lab | Topic | Files in `labs/` | Result, checked by a test |
|---|---|---|---|
| 1 | Registers and single stepping | `lab01_register_tracing` | AX = 01C9h, BX = 0085h, CX = 0064h |
| 2 | Number bases and expressions (32-bit, Irvine32) | `lab02_task1_1` to `lab02_task2_4` | 8 results, for example EAX = FFFFF513h (-2797) |
| 3 | Byte variables in 16-bit registers | `lab03_word_arithmetic` | BX = 0090h (144), OF = 0 |
| 4 | The same sum in 8-bit registers | `lab04_byte_arithmetic` | BL = 90h (144), OF = 1 |
| 5 | MOV, XCHG, LEA, ADD, SUB, INC, DEC | `lab05_...` (4 files) | INC on FFh gives 00h and does not change CF |
| 6 | NEG and CMP | `lab06_...` (5 files) | NEG on 80h stays 80h with OF = 1 |
| 7 | Addressing modes and arrays | `lab07_...` (5 files) | 1000h + 3000h stored as TOTAL = 4000h |
| 8 | Stack, procedures and LOOP | `lab08_...` (5 files) | array sums 0168h (360) and 0140h (320) |

## How to run

**In EMU8086 (Windows).** Open an `.asm` file, press *Emulate*, then *Single Step* (F8). Watch the register and flags windows. Lab 2 does not work there, because it uses 32-bit registers and the Irvine32 library. It is meant for MASM in Visual Studio.

**With the Python runner (Linux or WSL).** You need Python 3.12, git, make and gcc.

```bash
git clone https://github.com/Abdullah1018961/coal.git
cd coal
pip install -r requirements.txt
bash tools/build_jwasm.sh        # builds the free JWasm assembler

python tools/run8086.py cep/parking_fee.asm --trace
python tools/run8086.py cep/parking_fee.asm --set entry_time=10 --set exit_time=13
python tools/run8086.py labs/lab06_task5_larger_word.asm --set NUM1=25h --set NUM2=35h
python tools/make_figure.py      # draws the image again
```

Part of the trace:

```text
  #  Instruction                   AX   BX   CX   DX   SI   SP    CF ZF SF OF
 16  add al, 100                   002C 0032 0000 0000 000D 0100   1  0  0  0
 18  add al, 50                    0096 0032 0000 0000 000D 0100   0  0  1  1
```

A `?` in a flag column means the flag has no defined value, for example ZF after MUL.

### How the runner works

1. [JWasm](https://github.com/Baron-von-Riedesel/JWasm), a free MASM-compatible assembler, turns the `.asm` file into a DOS program.
2. [Unicorn](https://www.unicorn-engine.org/), a CPU emulator, executes it one instruction at a time in 16-bit mode.
3. The runner handles `INT 21h` itself: print a character (02h), print text (09h) and exit (4Ch).

Two kinds of program need help. The `.asm` files are not changed for this.

- **Labs 3 and 4** use the short EMU8086 COM form. JWasm also needs a memory model, `org 100h` inside the code section, and permission to use `c` as a variable name. The runner adds these to a temporary copy.
- **Lab 2** runs in 32-bit mode with a small stand-in for Irvine32 ([`tools/Irvine32.inc`](tools/Irvine32.inc)). I have not tested these files here with the real library.

## Project structure

```text
cep/      parking_fee.asm, the CEP project
labs/     30 programs from Labs 1 to 8
tools/    run8086.py        assemble, run and trace a program
          build_jwasm.sh    build the assembler from a fixed commit
          make_figure.py    draw the image in assets/
          Irvine32.inc      stand-in used for Lab 2
tests/    manual_tables.py holds the tables copied from my lab manual
assets/   image made from the trace
```

## Tests

```bash
pip install pytest ruff
pytest -q
ruff check .
```

The tests run every program and compare it with my lab manual and CEP report: registers and flags after each instruction, memory values, the stack and the loop passes.

**One difference from my manual.** Registers, flags and results all match, but some addresses do not. In Labs 5 and 7 the manual shows the first variable at offset 0000h. Here the offsets are different, because JWasm places the data right after the code:

| Program | Manual | Measured here |
|---|---|---|
| Lab 5 Task 3, `NUM1` | 0000h | 0004h |
| Lab 7 Task 1, `RESULT` | 0002h | 0008h |
| Lab 7 Task 3, `ARR` | 0000h | 000Ah |
| Lab 7 Task 4, `MARKS` | 0000h | 0008h |
| Lab 7 Task 5, `WARR` | 0000h | 000Ch |

So 0000h is not a fixed value: the offset depends on the assembler and linker. The tests check positions counted from the start of the data instead.

## Limitations

- These are emulator results, not results from a real 8086 chip. EMU8086 screenshots are not included.
- The parking program does not handle overnight parking. Entry 22 and exit 2 should be 4 hours, but the program stores 236 hours and a fee of Rs 11,900. A test records this.
- Input values are written in the data section. The programs do not read the keyboard.
- The lab programs are the code from my lab manual, with a title comment added and the spacing tidied. For Lab 2 the manual shows only the instructions, so the include, `main proc` and `exit` lines were added to make complete files.

---

**Abdullah Haider** · 2025(S)-CYS-69 · Section B<br>
CYS-222L Computer Organization and Assembly Language (Lab) · Lab instructor: Mr. Shahmeer Nawaz<br>
Department of Cyber Security, University of Engineering and Technology (UET), Lahore
