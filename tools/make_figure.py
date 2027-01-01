"""Draw assets/parking_fee_trace.png from a real run of cep/parking_fee.asm."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from run8086 import MAIN_FLAGS, Result, run

ROOT = Path(__file__).resolve().parent.parent
TEAL, SLATE, INK, LIGHT = "#0f766e", "#64748b", "#0f172a", "#e2e8f0"
TESTS = [  # label, instruction; the last match is used because "sub al, bl" runs twice
    ("1  Normal calculation", "add ax, [si]"),
    ("2  Carry", "add al, 100"),
    ("3  Signed overflow", "add al, 50"),
    ("4  Zero", "sub bl, al"),
    ("5  Exit before entry", "sub al, bl"),
]


def experiment(result: Result, instruction: str) -> tuple[str, str, str, list[int]]:
    """Register before, register after, decimal result and flags for one experiment."""
    number = [n for n, step in enumerate(result.steps) if step.text == instruction][-1]
    register = instruction.split()[1].rstrip(",").upper()
    digits = 4 if register == "AX" else 2
    before = result.steps[number - 1].reg(register)
    step = result.steps[number]
    after = step.reg(register)
    flags = [step.flags[name] for name in MAIN_FLAGS]
    return f"{register} = {before:0{digits}X}h", f"{after:0{digits}X}h", str(after), flags


def box(axes, x: float, y: float, width: float, height: float, face: str, edge: str) -> None:
    style = "round,pad=0,rounding_size=0.08"
    axes.add_patch(FancyBboxPatch((x, y), width, height, boxstyle=style, fc=face, ec=edge, lw=1.2))


def draw(result: Result, target: Path) -> None:
    figure, axes = plt.subplots(figsize=(10, 5.6), dpi=150)
    axes.set(xlim=(0, 12), ylim=(0.15, 6.8))
    axes.axis("off")
    values = result.variables
    axes.text(0.1, 6.45, "Smart Parking Fee Calculator: one real run", size=15, weight="bold",
              color=INK)  # fmt: skip

    cards = [
        ("Duration", f"{values['exit_time']} - {values['entry_time']}", values["duration"], "h"),
        ("Parking fee", f"{values['duration']} x {values['hourly_rate']}", values["parking_fee"],
         "Rs"),
        ("Final fee", f"{values['parking_fee']} + {values['extra_charges']}", values["final_fee"],
         "Rs"),
    ]  # fmt: skip
    for number, (title, formula, value, unit) in enumerate(cards):
        x = 0.1 + number * 4.05
        last = number == len(cards) - 1
        box(axes, x, 4.75, 3.7, 1.3, TEAL if last else "#f8fafc", TEAL if last else LIGHT)
        ink, muted = ("white", "white") if last else (INK, SLATE)
        amount = f"{value} {unit}" if unit == "h" else f"{unit} {value}"
        axes.text(x + 0.2, 5.72, f"{title} = {formula}", size=10.5, color=muted, va="center")
        axes.text(x + 0.2, 5.15, amount, size=18, weight="bold", color=ink, va="center")
        axes.text(x + 3.5, 5.15, f"{value:04X}h", size=11, family="monospace", color=muted,
                  va="center", ha="right")  # fmt: skip

    columns = [0.1, 2.85, 4.75, 6.5, 7.65]
    flag_x = [9.4 + 0.74 * n for n in range(4)]
    for x, title in zip(columns, ["Test", "Instruction", "Before", "Result", "Unsigned"],
                        strict=True):  # fmt: skip
        axes.text(x, 4.2, title, size=10, color=SLATE, weight="bold", va="center")
    for x, name in zip(flag_x, MAIN_FLAGS, strict=True):
        axes.text(x, 4.2, name, size=10, color=SLATE, weight="bold", va="center", ha="center")
    axes.plot([0.1, 11.9], [3.9, 3.9], color=SLATE, lw=1)

    for number, (label, instruction) in enumerate(TESTS):
        y = 3.5 - number * 0.72
        before, after, decimal, flags = experiment(result, instruction)
        axes.text(columns[0], y, label, size=11, color=INK, va="center")
        cells = [instruction, before, after, decimal]
        for x, cell in zip(columns[1:], cells, strict=True):
            axes.text(x, y, cell, size=11, family="monospace", color=INK, va="center")
        for x, flag in zip(flag_x, flags, strict=True):
            box(axes, x - 0.27, y - 0.23, 0.54, 0.46, TEAL if flag else "white",
                TEAL if flag else LIGHT)  # fmt: skip
            axes.text(x, y, str(flag), size=11, weight="bold" if flag else "normal",
                      color="white" if flag else SLATE, va="center", ha="center")  # fmt: skip
        if number < len(TESTS) - 1:
            axes.plot([0.1, 11.9], [y - 0.36, y - 0.36], color=LIGHT, lw=0.8)

    figure.savefig(target, bbox_inches="tight", facecolor="white")
    plt.close(figure)


if __name__ == "__main__":
    output = ROOT / "assets" / "parking_fee_trace.png"
    output.parent.mkdir(exist_ok=True)
    draw(run(ROOT / "cep" / "parking_fee.asm"), output)
    print(f"Saved {output}")
