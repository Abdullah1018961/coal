"""Checks for the runner itself: DOS services, options and error messages."""

from pathlib import Path

import pytest
import run8086
from run8086 import RunError, main, run

ROOT = Path(__file__).resolve().parent.parent
CEP = ROOT / "cep" / "parking_fee.asm"
PROGRAM = """
.model small
.stack 100h
.data
    TEXT db 'Hello$'
.code
main proc
{body}
    mov ax, 4C07h
    int 21h
main endp
end main
"""


def write(folder: Path, body: str) -> Path:
    path = folder / "test.asm"
    path.write_text(PROGRAM.format(body=body), encoding="utf-8")
    return path


def test_dos_output_and_exit_code(tmp_path):
    body = """
    mov ax, @data
    mov ds, ax
    mov ah, 09h
    mov dx, offset TEXT
    int 21h
    mov ah, 02h
    mov dl, '!'
    int 21h"""
    result = run(write(tmp_path, body))
    assert result.output == "Hello!"
    assert result.exit_code == 7


def test_trace_from_command_line(capsys):
    assert main([str(CEP), "--trace"]) == 0
    printed = capsys.readouterr().out
    assert "add al, 100                   002C" in printed
    assert "final_fee" in printed


def test_set_accepts_decimal_and_hex(capsys):
    assert main([str(CEP), "--set", "entry_time=10", "--set", "exit_time=0Dh"]) == 0
    assert "00FAh = 250" in capsys.readouterr().out  # 3 x 50 + 100


def test_value_too_big_for_a_byte():
    with pytest.raises(RunError, match="does not fit"):
        run(CEP, {"exit_time": 300})


def test_unknown_variable():
    with pytest.raises(RunError, match="No variable"):
        run(CEP, {"price": 1})


def test_wrong_code_reports_the_assembler_error(tmp_path):
    with pytest.raises(RunError, match="does not assemble"):
        run(write(tmp_path, "    mov ax, bl"))


def test_endless_loop_is_stopped(tmp_path, monkeypatch):
    monkeypatch.setattr(run8086, "STEP_LIMIT", 50)
    with pytest.raises(RunError, match="endless loop"):
        run(write(tmp_path, "again: jmp again"))


def test_unsupported_dos_service(tmp_path):
    with pytest.raises(RunError, match="not supported"):
        run(write(tmp_path, "    mov ah, 01h\n    int 21h"))


def test_missing_file(capsys):
    assert main(["no_such_file.asm"]) == 1
    assert "File not found" in capsys.readouterr().err


def test_missing_assembler(monkeypatch, tmp_path):
    monkeypatch.setattr(run8086, "TOOLS", tmp_path)
    monkeypatch.setenv("JWASM", "")
    monkeypatch.setenv("PATH", "")
    with pytest.raises(RunError, match="build_jwasm.sh"):
        run(CEP)
