"""Read whole-process counters and the second LAMMPS loop from each repeat."""

import argparse
import csv
from pathlib import Path
import re
import sys


def read_counters(path):
    if not path.is_file():
        return {}
    with path.open(newline="") as stream:
        return {
            row[2].strip(): int(row[0])
            for row in csv.reader(stream)
            if len(row) >= 3 and row[0].strip().isdigit()
        }


def timed_loop(path):
    if not path.is_file():
        return None
    loops = re.findall(
        r"^Loop time of (\S+) on (\d+) procs for (\d+) steps\b",
        path.read_text(),
        re.MULTILINE,
    )
    if len(loops) >= 2 and loops[0][1:] == ("1", "25") and loops[1][1:] == ("1", "100"):
        return float(loops[1][0])
    return None


def display(value):
    return "unavailable" if value is None else f"{value:.8g}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path)
    parser.add_argument("--a64fx-seconds", type=float)
    parser.add_argument("--epyc7742-seconds", type=float)
    args = parser.parse_args()
    references = (args.a64fx_seconds, args.epyc7742_seconds)
    if any(value is not None and value <= 0 for value in references):
        parser.error("Deucalion loop times must be positive")

    writer = csv.writer(sys.stdout)
    writer.writerow([
        "repeat", "instructions", "cycles", "ipc", "ipc_over_a64fx",
        "ipc_over_epyc7742", "loop_seconds", "a64fx_over_karolina_time",
        "epyc7742_over_karolina_time",
    ])
    for repeat in range(1, 4):
        folder = args.job / f"repeat-{repeat}"
        counters = read_counters(folder / "counters.csv")
        instructions = counters.get("instructions")
        cycles = counters.get("cycles")
        ipc = instructions / cycles if instructions is not None and cycles else None
        seconds = timed_loop(folder / "log.lammps")
        writer.writerow([
            repeat,
            instructions if instructions is not None else "unavailable",
            cycles if cycles is not None else "unavailable",
            display(ipc),
            display(ipc / 0.611 if ipc is not None else None),
            display(ipc / 1.405 if ipc is not None else None),
            display(seconds),
            *(display(value / seconds if value is not None and seconds else None)
              for value in references),
        ])


if __name__ == "__main__":
    main()
