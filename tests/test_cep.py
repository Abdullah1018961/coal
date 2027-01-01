"""Check the parking fee program against the tables in my CEP report."""

from pathlib import Path

import pytest
from run8086 import MAIN_FLAGS, run

CEP = Path(__file__).resolve().parent.parent / "cep" / "parking_fee.asm"


@pytest.fixture(scope="module")
def result():
    return run(CEP)


def test_duration_fee_and_total(result):
    assert result.variables["duration"] == 0x05 == 5
    assert result.variables["parking_fee"] == 0x00FA == 250
    assert result.variables["final_fee"] == 0x015E == 350


def test_final_fee_is_left_in_dx(result):
    assert result.last.reg("DX") == 0x015E


def test_vehicle_count_goes_up_then_back_to_zero(result):
    texts = [step.text for step in result.steps]
    assert texts.index("inc vehicle_count") < texts.index("dec vehicle_count")
    assert result.variables["vehicle_count"] == 0


@pytest.mark.parametrize(
    ("instruction", "register", "value", "expected_flags"),
    [
        ("add ax, [si]", "AX", 0x015E, (0, 0, 0, 0)),  # Test 1: normal calculation
        ("add al, 100", "AL", 0x2C, (1, 0, 0, 0)),  # Test 2: carry
        ("add al, 50", "AL", 0x96, (0, 0, 1, 1)),  # Test 3: signed overflow
        ("sub bl, al", "BL", 0x00, (0, 1, 0, 0)),  # Test 4: zero
        ("sub al, bl", "AL", 0xEC, (1, 0, 1, 0)),  # Test 5: exit before entry
    ],
)
def test_flag_experiments(result, instruction, register, value, expected_flags):
    # "sub al, bl" runs twice. Test 5 is the last one.
    step = [step for step in result.steps if step.text == instruction][-1]
    assert step.reg(register) == value
    assert tuple(step.flags[name] for name in MAIN_FLAGS) == expected_flags


def test_mul_flags(result):
    (step,) = [step for step in result.steps if step.text == "mul bl"]
    assert step.reg("AX") == 250
    assert (step.flags["CF"], step.flags["OF"]) == (0, 0)  # the product fits in AL
    assert (step.flags["ZF"], step.flags["SF"]) == (None, None)  # undefined after MUL


@pytest.mark.parametrize(
    ("entry", "exit_", "rate", "extra"),
    [(9, 14, 50, 100), (0, 23, 255, 1000), (10, 10, 50, 100), (8, 9, 1, 0)],
)
def test_formula_with_other_inputs(entry, exit_, rate, extra):
    inputs = {"entry_time": entry, "exit_time": exit_, "hourly_rate": rate, "extra_charges": extra}
    final_fee = run(CEP, inputs).variables["final_fee"]
    assert final_fee == (exit_ - entry) * rate + extra


def test_overnight_parking_gives_a_wrong_fee():
    """Known limitation: 22:00 to 02:00 is 4 hours, but the program stores 236."""
    result = run(CEP, {"entry_time": 22, "exit_time": 2})
    assert result.variables["duration"] == 236
    assert result.variables["final_fee"] == 11900
