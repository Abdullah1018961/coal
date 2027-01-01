"""Assemble one .asm file with JWasm, run it in an emulated x86 CPU and show each step.

python tools/run8086.py cep/parking_fee.asm --trace
python tools/run8086.py cep/parking_fee.asm --set entry_time=10 --set exit_time=13
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

import unicorn
from unicorn import x86_const as x86

TOOLS = Path(__file__).resolve().parent
FLAG_BITS = {"CF": 0, "PF": 2, "AF": 4, "ZF": 6, "SF": 7, "OF": 11}
MAIN_FLAGS = ("CF", "ZF", "SF", "OF")
WORD_REGS = ("AX", "BX", "CX", "DX", "SI", "DI", "BP", "SP", "IP", "CS", "DS", "SS", "ES")
LONG_REGS = ("EAX", "EBX", "ECX", "EDX", "ESI", "EDI", "EBP", "ESP", "EIP")
# These instructions never change the flags.
KEEPS_FLAGS = {"mov", "lea", "xchg", "push", "pop", "call", "ret", "loop", "jae"}

PSP_SEGMENT = 0x0F74  # where DOS put lab 1 in the Turbo Debugger screenshot of my report
MEMORY_SIZE = 0x110000
STEP_LIMIT = 100_000


class RunError(Exception):
    """The program could not be assembled or executed."""


@dataclass
class Step:
    """CPU state right after one instruction."""

    text: str
    regs: dict[str, int]
    flags: dict[str, int | None]  # None = the CPU manual calls the flag undefined
    stack_top: int

    def reg(self, name: str) -> int:
        """Read a register. 8-bit halves such as AL and BH also work."""
        name = name.upper()
        if name in self.regs:
            return self.regs[name]
        word = self.regs[name[0] + "X"]
        return word >> 8 if name[1] == "H" else word & 0xFF


@dataclass
class Program:
    """Everything the runner needs from the assembler."""

    kind: str  # "exe", "com" or "irvine32"
    image: bytes
    source_lines: dict[int, str]  # code offset -> source line
    symbols: dict[str, tuple[int, int]]  # name -> (offset in the image, size in bytes)


@dataclass
class Result:
    start: Step
    steps: list[Step]
    variables: dict[str, int]  # name -> final value
    offsets: dict[str, int]  # name -> offset from DS
    output: str
    exit_code: int
    dumps: list[Step] = field(default_factory=list)  # state at each call DumpRegs

    @property
    def last(self) -> Step:
        """State just before the program starts its exit call (mov ah, 4Ch)."""
        for number, step in enumerate(self.steps):
            if step.text.lower().startswith("mov ah, 4ch"):
                return self.steps[number - 1]
        return self.steps[-1]


# ---------------------------------------------------------------- assembling


def find_jwasm() -> str:
    """Look in the JWASM variable, then tools/jwasm, then PATH."""
    places = [os.environ.get("JWASM"), str(TOOLS / "jwasm"), shutil.which("jwasm")]
    for place in places:
        if place and Path(place).is_file():
            return place
    raise RunError("JWasm was not found. Run: bash tools/build_jwasm.sh")


def prepare(source: str) -> tuple[str, str]:
    """Return the program kind and the text for JWasm. The .asm file is never changed."""
    if re.search(r"(?im)^\s*include\s+irvine32\.inc", source):
        return "irvine32", source
    if not re.search(r"(?im)^\s*org\s+100h", source):
        return "exe", source
    # Labs 3 and 4 use the short EMU8086 form of a COM program. MASM-style assemblers want a
    # memory model, want ORG inside the code segment, and reserve the name "c" for the C language.
    source = re.sub(r"(?im)^\s*org\s+100h", ".model tiny\noption nokeyword:<c>", source)
    source = re.sub(r"(?im)^\s*\.code", ".code\norg 100h", source)
    return "com", source


def assemble(path: str | Path) -> Program:
    """Assemble a file and read the code, the source lines and the variable offsets."""
    path = Path(path)
    if not path.is_file():
        raise RunError(f"File not found: {path}")
    kind, source = prepare(path.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        (work / "prog.asm").write_text(source, encoding="utf-8")
        output_format = "-mz" if kind == "exe" else "-bin"
        command = [find_jwasm(), "-nologo", output_format, f"-I{TOOLS}"]
        command += ["-Fl=prog.lst", "-Fo=prog.bin", "prog.asm"]
        done = subprocess.run(command, cwd=work, capture_output=True, text=True)
        if done.returncode != 0 or not (work / "prog.bin").is_file():
            raise RunError(f"{path} does not assemble:\n{done.stdout}{done.stderr}")
        image = (work / "prog.bin").read_bytes()
        listing = (work / "prog.lst").read_text(encoding="utf-8", errors="replace")
    lines, symbols = read_listing(listing)
    return Program(kind, image, lines, symbols)


def read_listing(listing: str) -> tuple[dict[int, str], dict[str, tuple[int, int]]]:
    """Get the source line for each code offset, and where each variable is stored."""
    code, _, tables = listing.partition("Binary Map:")
    lines: dict[int, str] = {}
    in_code = False
    for line in code.splitlines():
        text = line[32:].split(";")[0].strip()
        if text.lower() in (".code", ".data"):
            in_code = text.lower() == ".code"
        match = re.match(r"([0-9A-F]{4,8}) [0-9A-F]{2}", line)
        if in_code and match:
            # The listing shows @data by its real name, DGROUP.
            lines[int(match[1], 16)] = text.replace("DGROUP", "@data")

    starts = dict(re.findall(r"(?m)^(_TEXT|_DATA)\s+([0-9A-F]+)", tables))  # file positions
    base = int(starts.get("_DATA", "0"), 16) - int(starts["_TEXT"], 16)
    symbols = {}
    for name, kind, value in re.findall(
        r"(?m)^(\w+) [ .]*\s(Byte|Word)\S*\s+([0-9A-F]+)h _DATA", tables
    ):
        symbols[name] = (base + int(value, 16), 1 if kind == "Byte" else 2)
    return lines, symbols


# ------------------------------------------------------------------- running


class Machine:
    """An x86 CPU with memory, and the few DOS services that small lab programs need."""

    def __init__(self, program: Program) -> None:
        self.program = program
        self.is_32bit = program.kind == "irvine32"
        mode = unicorn.UC_MODE_32 if self.is_32bit else unicorn.UC_MODE_16
        self.cpu = unicorn.Uc(unicorn.UC_ARCH_X86, mode)
        self.cpu.mem_map(0, MEMORY_SIZE)
        self.names = LONG_REGS if self.is_32bit else WORD_REGS
        self.output = ""
        self.exit_code: int | None = None
        self.undefined: set[str] = set()  # flags with no defined value right now
        self.image_base = 0
        self.load()

    def get(self, name: str) -> int:
        return self.cpu.reg_read(getattr(x86, f"UC_X86_REG_{name}"))

    def put(self, name: str, value: int) -> None:
        self.cpu.reg_write(getattr(x86, f"UC_X86_REG_{name}"), value)

    def load(self) -> None:
        """Place the program in memory the way DOS does, and set the first registers."""
        image = self.program.image
        if self.is_32bit:
            self.cpu.mem_write(0, image)
            self.put("ESP", MEMORY_SIZE - 0x1000)
            return
        if self.program.kind == "com":  # code, data and stack share one segment
            self.image_base = PSP_SEGMENT * 16 + 0x100
            self.cpu.mem_write(self.image_base, image)
            registers = {"CS": PSP_SEGMENT, "SS": PSP_SEGMENT, "IP": 0x100, "SP": 0xFFFE}
        else:  # EXE: the header says where the code starts and which words to adjust
            head = struct.unpack_from("<14H", image)
            relocations, header_size, table = head[3], head[4] * 16, head[12]
            segment = PSP_SEGMENT + 0x10
            self.image_base = segment * 16
            body = bytearray(image[header_size:])
            for number in range(relocations):
                offset, part = struct.unpack_from("<2H", image, table + 4 * number)
                place = part * 16 + offset
                value = struct.unpack_from("<H", body, place)[0] + segment
                struct.pack_into("<H", body, place, value & 0xFFFF)
            self.cpu.mem_write(self.image_base, bytes(body))
            registers = {"SS": segment + head[7], "SP": head[8]}
            registers |= {"IP": head[10], "CS": segment + head[11]}
        for name, value in ({"DS": PSP_SEGMENT, "ES": PSP_SEGMENT} | registers).items():
            self.put(name, value)

    def address(self, variable: str) -> tuple[int, int]:
        """Memory address and size of a variable."""
        for name, (offset, size) in self.program.symbols.items():
            if name.lower() == variable.lower():
                return self.image_base + offset, size
        raise RunError(f"No variable named {variable!r} in this program")

    def read(self, variable: str) -> int:
        address, size = self.address(variable)
        return int.from_bytes(self.cpu.mem_read(address, size), "little")

    def write(self, variable: str, value: int) -> None:
        address, size = self.address(variable)
        if not 0 <= value < 256**size:
            raise RunError(f"{value} does not fit in {variable} ({size} byte)")
        self.cpu.mem_write(address, value.to_bytes(size, "little"))

    def state(self, text: str = "") -> Step:
        bits = self.get("EFLAGS")
        flags: dict[str, int | None] = {n: bits >> b & 1 for n, b in FLAG_BITS.items()}
        flags |= dict.fromkeys(self.undefined)
        regs = {name: self.get(name) for name in self.names}
        top = regs["ESP"] if self.is_32bit else regs["SS"] * 16 + regs["SP"]
        size = 4 if self.is_32bit else 2
        return Step(text, regs, flags, int.from_bytes(self.cpu.mem_read(top, size), "little"))

    def step(self) -> Step:
        """Execute one instruction and return the new state."""
        offset = self.get("EIP") if self.is_32bit else self.get("IP")
        address = offset if self.is_32bit else self.get("CS") * 16 + offset
        text = self.program.source_lines.get(offset, "?")
        code = self.cpu.mem_read(address, 2)
        if code[0] == 0xCD:  # INT n is handled here, not by the CPU
            self.put("EIP" if self.is_32bit else "IP", offset + 2)
            self.interrupt(code[1])
        else:
            self.cpu.emu_start(address, MEMORY_SIZE, count=1)
        name = text.split()[0].lower()
        if name == "mul":  # ZF and SF have no defined value after MUL
            self.undefined = {"ZF", "SF"}
        elif name not in KEEPS_FLAGS:
            self.undefined = set()
        return self.state(text)

    def interrupt(self, number: int) -> None:
        if self.is_32bit and number == 0xF1:  # DumpRegs: run() saves the state
            return
        if self.is_32bit and number == 0xF2:  # exit
            self.exit_code = 0
            return
        service = self.get("AH")
        if number == 0x21 and service == 0x4C:  # end the program
            self.exit_code = self.get("AL")
        elif number == 0x21 and service == 0x02:  # print the character in DL
            self.output += chr(self.get("DL"))
        elif number == 0x21 and service == 0x09:  # print text up to "$"
            address = self.get("DS") * 16 + self.get("DX")
            while (char := self.cpu.mem_read(address, 1)[0]) != ord("$"):
                self.output += chr(char)
                address += 1
        else:
            raise RunError(f"INT {number:02X}h with AH={service:02X}h is not supported")


def run(path: str | Path, values: dict[str, int] | None = None) -> Result:
    """Assemble and run a file. `values` replaces variables before the first instruction."""
    machine = Machine(assemble(path))
    for name, value in (values or {}).items():
        machine.write(name, value)
    start = machine.state("(start)")
    steps: list[Step] = []
    dumps: list[Step] = []
    while machine.exit_code is None:
        if len(steps) >= STEP_LIMIT:
            raise RunError(f"Stopped after {STEP_LIMIT} instructions: endless loop?")
        step = machine.step()
        steps.append(step)
        if step.text == "int 0F1h":
            dumps.append(step)
    names = machine.program.symbols
    variables = {name: machine.read(name) for name in names}
    offsets = {}
    if not machine.is_32bit:
        data_start = machine.get("DS") * 16
        offsets = {name: machine.address(name)[0] - data_start for name in names}
    return Result(start, steps, variables, offsets, machine.output, machine.exit_code, dumps)


# ------------------------------------------------------------------ printing


def format_trace(steps: list[Step]) -> str:
    """One line per instruction, with the main registers and flags after it."""
    is_32bit = "EAX" in steps[0].regs
    names = LONG_REGS[:4] if is_32bit else ("AX", "BX", "CX", "DX", "SI", "SP")
    digits = 8 if is_32bit else 4
    header = f"{'#':>3}  {'Instruction':<30}"
    header += " ".join(f"{name:<{digits}}" for name in names)
    lines = [header + "  " + " ".join(MAIN_FLAGS)]
    for number, step in enumerate(steps, 1):
        line = f"{number:>3}  {step.text:<30}"
        line += " ".join(f"{step.regs[name]:0{digits}X}" for name in names)
        flags = ["?" if step.flags[f] is None else str(step.flags[f]) for f in MAIN_FLAGS]
        lines.append(line + "   " + "  ".join(flags))
    return "\n".join(lines)


def parse_value(text: str) -> tuple[str, int]:
    """Read NAME=VALUE. The value may be decimal (14) or hexadecimal (0Eh)."""
    name, _, number = text.partition("=")
    try:
        value = int(number[:-1], 16) if number[-1:] in ("h", "H") else int(number)
    except ValueError:
        raise argparse.ArgumentTypeError(f"expected NAME=NUMBER, got {text!r}") from None
    return name, value


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run an 8086 lab program and show the CPU state.")
    parser.add_argument("file", help="an .asm file, for example cep/parking_fee.asm")
    parser.add_argument("--trace", action="store_true", help="show every instruction")
    parser.add_argument(
        "--set", action="append", default=[], type=parse_value, metavar="NAME=VALUE",
        help="change a variable before the run, for example exit_time=18 or NUM1=25h",
    )  # fmt: skip
    options = parser.parse_args(arguments)
    try:
        result = run(options.file, dict(options.set))
    except RunError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(format_trace(result.steps if options.trace else [result.last]))
    if result.variables:
        print("\nVariables at the end")
        for name, value in result.variables.items():
            print(f"  {name:<14} DS:{result.offsets[name]:04X}  {value:04X}h = {value}")
    if result.output:
        print(f"\nScreen output\n{result.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
