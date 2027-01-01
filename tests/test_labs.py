"""Run every lab program and compare it with the values printed in my lab manual."""

from pathlib import Path

import pytest
from manual_tables import LAB2_RESULTS, TABLES
from run8086 import MAIN_FLAGS, Step, run

LABS = Path(__file__).resolve().parent.parent / "labs"
ARRAYS = {
    "lab05_task3_lea_address_data": "NUM1",
    "lab07_task4_byte_array": "MARKS",
    "lab07_task5_word_array": "WARR",
}


def run_lab(name: str, **values: int):
    return run(LABS / f"{name}.asm", values)


def flags(step: Step) -> tuple[int | None, ...]:
    """CF, ZF, SF and OF."""
    return tuple(step.flags[name] for name in MAIN_FLAGS)


def after(result, instruction: str) -> list[Step]:
    """Every step where this instruction was executed."""
    return [step for step in result.steps if step.text == instruction]


def test_all_lab_programs_are_here():
    assert len(list(LABS.glob("*.asm"))) == 30


@pytest.mark.parametrize("path", sorted(LABS.glob("*.asm")), ids=lambda path: path.stem)
def test_program_assembles_and_ends(path):
    result = run(path)
    assert result.steps
    assert all(step.text != "?" for step in result.steps)


@pytest.mark.parametrize("name", TABLES)
def test_trace_matches_manual_table(name):
    result = run_lab(name)
    header, *rows = [line.split("|") for line in TABLES[name].strip().splitlines()]
    columns = header[1].split()
    instructions = [row[0].strip() for row in rows]
    # The manual tables start after "mov ax, @data / mov ds, ax" and stop before the exit call.
    first = [step.text for step in result.steps].index(instructions[0])
    steps = result.steps[first : first + len(rows)]
    assert [step.text for step in steps] == instructions

    for (_, cells), step in zip(rows, steps, strict=True):
        for column, expected in zip(columns, cells.split(), strict=True):
            if expected == "-":
                continue
            if column in step.flags:
                actual = step.flags[column]
            elif column == "TOP":
                actual = step.stack_top
            elif column == "OFFSET":
                actual = step.reg("SI") - result.offsets[ARRAYS[name]]
            else:
                actual = step.reg(column)
            assert actual == int(expected, 16), f"{column} after {step.text}"


def test_lab1_start_matches_turbo_debugger_screenshot():
    start = run_lab("lab01_register_tracing").start.regs
    expected = {"CS": 0x0F84, "DS": 0x0F74, "SS": 0x0F86, "SP": 0x0100, "IP": 0, "AX": 0}
    assert {name: start[name] for name in expected} == expected


def test_lab1_ip_pf_af_match_lab_report():
    steps = run_lab("lab01_register_tracing").steps[:9]
    expected_ip = [0x03, 0x06, 0x09, 0x0B, 0x0D, 0x10, 0x13, 0x15, 0x17]
    assert [step.reg("IP") for step in steps] == expected_ip
    assert [step.flags["PF"] for step in steps] == [0, 0, 0, 0, 0, 0, 0, 1, 1]
    assert [step.flags["AF"] for step in steps] == [0, 0, 0, 1, 0, 0, 0, 0, 0]


@pytest.mark.parametrize(("name", "register", "hex_value", "decimal"), LAB2_RESULTS)
def test_lab2_dumpregs_value(name, register, hex_value, decimal):
    (dump,) = run_lab(name).dumps
    assert dump.reg(register) == hex_value
    assert hex_value - (2**32 if hex_value >= 2**31 else 0) == decimal


def test_lab5_flags_record():
    result = run_lab("lab05_flags_record")
    expected = {
        "add al, bl": (0x08, (0, 0, 0, 0)),
        "sub al, bl": (0x00, (0, 1, 0, 0)),
        "inc al": (0x00, (0, 1, 0, 0)),
        "dec al": (0xFF, (0, 0, 1, 0)),
    }
    for instruction, (value, expected_flags) in expected.items():
        (step,) = after(result, instruction)
        assert (step.reg("AL"), flags(step)) == (value, expected_flags)


def test_lab6_neg_table():
    steps = after(run_lab("lab06_task2_neg"), "neg al")
    assert [(step.reg("AL"), flags(step)) for step in steps] == [
        (0xF6, (1, 0, 1, 0)),  # +10 becomes -10
        (0x00, (0, 1, 0, 0)),  # 0 stays 0
        (0x80, (1, 0, 1, 1)),  # -128 stays -128
    ]


def test_lab6_cmp_table():
    steps = after(run_lab("lab06_task3_cmp_bytes"), "cmp al, bl")
    assert [(step.reg("AL"), step.reg("BL"), flags(step)) for step in steps] == [
        (0x25, 0x25, (0, 1, 0, 0)),
        (0x25, 0x20, (0, 0, 0, 0)),
        (0x25, 0x30, (1, 0, 1, 0)),
    ]


@pytest.mark.parametrize(
    ("num1", "num2", "cf", "zf", "jae_taken", "larger"),
    [
        (0x0040, 0x0030, 0, 0, True, 0x0040),
        (0x0025, 0x0035, 1, 0, False, 0x0035),
        (0x0025, 0x0025, 0, 1, True, 0x0025),
        (0xFFFF, 0x0001, 0, 0, True, 0xFFFF),  # extra: a signed compare would choose 1
    ],
)
def test_lab6_larger_word(num1, num2, cf, zf, jae_taken, larger):
    result = run_lab("lab06_task5_larger_word", NUM1=num1, NUM2=num2)
    (compare,) = after(result, "cmp ax, bx")
    assert (compare.flags["CF"], compare.flags["ZF"]) == (cf, zf)
    assert (after(result, "mov cx, bx") == []) == jae_taken
    assert result.last.reg("CX") == larger


def test_lab7_result_is_third_byte_of_data():
    result = run_lab("lab07_task1_add_store")
    assert result.variables["RESULT"] == 0x3A
    assert result.offsets["RESULT"] - result.offsets["NUM1"] == 2


def test_lab7_addressing_modes():
    result = run_lab("lab07_task3_addressing_modes")
    (copied,) = after(result, "mov ah, al")
    assert copied.reg("AX") == 0x0505
    last = result.last
    assert (last.reg("CL"), last.reg("DL"), last.reg("DH")) == (0x10, 0x10, 0x40)
    assert last.reg("SI") == result.offsets["ARR"]


def test_lab7_total_in_memory():
    assert run_lab("lab07_task5_word_array").variables["TOTAL"] == 0x4000


def test_lab8_pass_by_pass_record():
    result = run_lab("lab08_task4_array_sum")
    loads = after(result, "mov bl, [si]")
    sums = after(result, "add ax, bx")
    loops = after(result, "loop again")
    assert [step.reg("BL") for step in loads] == [10, 20, 30, 40, 50, 60, 70, 80]
    assert [step.reg("SI") - result.offsets["ARR"] for step in loads] == list(range(8))
    assert [step.reg("AX") for step in sums] == [
        0x000A, 0x001E, 0x003C, 0x0064, 0x0096, 0x00D2, 0x0118, 0x0168,
    ]  # fmt: skip
    assert [step.reg("CX") for step in loops] == [7, 6, 5, 4, 3, 2, 1, 0]
    assert result.last.reg("SI") == result.offsets["ARR"] + 8
    assert result.variables["TOTAL"] == 0x0168


def test_lab8_procedure_sums_both_arrays():
    result = run_lab("lab08_task5_sum_arr_proc")
    assert result.variables["TOTAL1"] == 0x0168 == 360
    assert result.variables["TOTAL2"] == 0x0140 == 320
    assert [step.reg("SP") for step in after(result, "ret")] == [0x0100, 0x0100]
