"""Check exact completed LAMMPS runs and plot loop time versus MPI ranks."""
import argparse
import csv
import json
import math
import os
import re
from pathlib import Path
from statistics import mean

from prepare import MODES, RANKS, ROOT, SIZES, SMOKE

LOOP = re.compile(r"^Loop time of (\S+) on (\d+) procs for (\d+) steps with (\d+) atoms",
                  re.MULTILINE)
TIMING_SECTIONS = ("Pair", "Neigh", "Comm", "Modify", "Output", "Other")


def thermo_rows(log, columns):
    rows = {}
    reading = False
    for line in log.splitlines():
        fields = line.split()
        if fields[:len(columns)] == columns:
            reading = True
        elif fields and reading:
            try:
                step = int(fields[0])
                if len(fields) >= len(columns):
                    rows[step] = [float(v) for v in fields[1:]]
            except ValueError:
                reading = False
    return rows


def check_case(directory, case):
    log = (directory / "log.lammps").read_text()
    loops = LOOP.findall(log)
    if len(loops) != 2 or "Total wall time:" not in log:
        raise ValueError("Expected two complete LAMMPS run loops and clean shutdown")
    for (seconds, ranks, steps, atoms), expected in zip(loops, ("warmup", "timed")):
        if int(ranks) != case["ranks"] or int(steps) != case[expected]:
            raise ValueError("Rank or step count differs from the case specification")
        if not math.isfinite(float(seconds)) or float(seconds) <= 0 or int(atoms) <= 0:
            raise ValueError("Invalid run time or particle count")
    rows = thermo_rows(log, ["Step", "Atoms", "Time"])
    start, finish = 0, case["warmup"] + case["timed"]
    if start not in rows or int(rows[start][0]) != case["particles"]:
        raise ValueError("Unexpected initial particle count")
    if finish not in rows or not all(math.isfinite(v) for v in rows[finish]):
        raise ValueError("Missing or nonfinite final thermodynamics")
    if not re.search(r"^fix +3 all " + ("wlblmp " if case["mode"] == "coupled"
                                       else "wlblmp/nocoup "), log, re.MULTILINE):
        raise ValueError("Unexpected LBM fix")
    return dict(case, job_id=os.environ.get("SLURM_JOB_ID", ""),
                warmup_seconds=float(loops[0][0]), seconds=float(loops[1][0]),
                timed_start_atoms=int(rows[case["warmup"]][0]),
                timed_end_atoms=int(rows[finish][0]))


def check_equilibration():
    log = Path("log.lammps").read_text()
    dataset = Path("equilibrated.data.tmp")
    rows = thermo_rows(log, ["Step", "Atoms", "Temp", "Press", "PotEng"])
    case = Path.cwd().name
    length, width, pressure = SIZES[case]
    expected_atoms = 3 * (length - 18) * width**2
    if 10000 not in rows or not dataset.is_file() or "Total wall time:" not in log:
        raise ValueError("DPD equilibration did not reach 10000 and write a new dataset")
    windows = []
    for low, high in ((5000, 7500), (7500, 10000)):
        samples = [v for step, v in rows.items() if low < step <= high]
        if len(samples) != 10 or any(int(v[0]) != expected_atoms for v in samples):
            raise ValueError("Unexpected periodic MD sampling or particle count")
        windows.append([mean(v[index] for v in samples) for index in (1, 2, 3)])
    previous, last = windows
    values = previous + last
    if not all(math.isfinite(v) and v > 0 for v in values):
        raise ValueError("Nonfinite or nonpositive DPD state")
    if abs(last[0] - 1) > 0.03 or abs(last[1] / pressure - 1) > 0.05:
        raise ValueError("MD temperature or pressure differs from the reference")
    if any(abs(v / prior - 1) > limit for v, prior, limit in zip(last, previous, (.03, .05, .03))):
        raise ValueError("Drift between the two DPD equilibration windows exceeds the screen")
    with dataset.open() as stream:
        header = "".join(next(stream) for _ in range(12))
    for expected in (f"{expected_atoms} atoms", f"0 {length} xlo xhi",
                     f"0 {width} ylo yhi", f"0 {width} zlo zhi"):
        if expected not in header:
            raise ValueError("Generated dataset geometry mismatch: " + expected)
    Path("equilibration_check.json").write_text(json.dumps(
        {"steps": 10000, "atoms": expected_atoms, "previous": previous, "last": last,
         "columns": ["temperature", "pressure", "potential_energy"]}, indent=2) + "\n")


def read_cases(path):
    return json.loads(path.read_text())


def timed_sections(row):
    log_path = Path(row["directory"]) / "log.lammps"
    log = log_path.read_text()
    loops = list(LOOP.finditer(log))
    if len(loops) != 2 or "Total wall time:" not in log:
        raise ValueError(f"Missing completed timed loop in {log_path}")
    seconds, ranks, steps, _ = loops[1].groups()
    if (float(seconds), int(ranks), int(steps)) != (row["seconds"], row["ranks"], row["timed"]):
        raise ValueError(f"Timed loop differs from the verified measurement in {log_path}")
    _, header, table = log[loops[1].end():].partition("MPI task timing breakdown:")
    table = table.partition("Nlocal:")[0]
    sections = {}
    for line in table.splitlines():
        fields = [field.strip() for field in line.split("|")]
        if fields[0] not in TIMING_SECTIONS:
            continue
        section = fields[0]
        if len(fields) != 6 or section in sections:
            raise ValueError(f"Invalid {section} timing row in {log_path}")
        sections[section] = (float(fields[2]), float(fields[5]))
    if (not header or set(sections) != set(TIMING_SECTIONS)
            or not all(math.isfinite(value) and value >= 0
                       for values in sections.values() for value in values)
            or not math.isclose(sum(share for _, share in sections.values()), 100, abs_tol=0.04)):
        raise ValueError(f"Incomplete or inconsistent timing breakdown in {log_path}")
    return sections


def plot_timing_breakdown(plt, rows, case_count):
    sections_by_case = {
        (row["size"], row["mode"], row["ranks"]): timed_sections(row) for row in rows
    }
    with (ROOT / "timing_breakdown.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["size", "mode", "ranks", "job_id", "section", "avg_seconds", "percent"])
        for row in rows:
            key = (row["size"], row["mode"], row["ranks"])
            for section in TIMING_SECTIONS:
                writer.writerow([*key, row["job_id"], section, *sections_by_case[key][section]])

    fig, axes = plt.subplots(3, 2, figsize=(10, 8), sharex=True, sharey=True)
    labels = ("Pair forces", "Neighbor lists", "Communication", "Modify", "Output", "Other")
    colors = ("#4977a3", "#65a68a", "#e9bc64", "#b85d55", "#8e76a5", "#b9bdc2")
    markers = ("o", "s", "^", "D", "x", "+")
    for panels, (size, (length, width, _)) in zip(axes, SIZES.items()):
        for ax, mode in zip(panels, MODES):
            ax.set_title(f"{length}×{width}×{width} · " + ("Coupled" if mode == "coupled" else "Uncoupled"))
            for section, color, marker in zip(TIMING_SECTIONS, colors, markers):
                shares = [sections_by_case.get((size, mode, rank), {}).get(
                    section, (0, math.nan))[1] for rank in RANKS]
                ax.plot(RANKS, shares, color=color, marker=marker, markersize=4)
            ax.set_xscale("log", base=2)
            ax.set_axisbelow(True)
            ax.grid(axis="y", color="#dddddd", linewidth=0.7)
            ax.set_ylim(-2, 100)
            ax.set_yticks(range(0, 101, 25))
            ax.set_xticks(RANKS, [str(rank) for rank in RANKS])

    from matplotlib.lines import Line2D
    fig.legend([Line2D([], [], color=color, marker=marker, markersize=4)
                for color, marker in zip(colors, markers)], labels,
               loc="lower center", ncol=6, frameon=False, bbox_to_anchor=(0.5, 0.004))
    title = "LAMMPS timing breakdown over 5,000 EQ steps"
    if len(rows) < case_count:
        title += f" ({len(rows)}/{case_count} cases complete)"
    fig.suptitle(title)
    fig.supylabel("Share of LAMMPS loop time (%)")
    fig.supxlabel("MPI ranks", y=0.047)
    fig.tight_layout(rect=(0.03, 0.072, 1, 0.96))
    for extension in ("pdf", "png"):
        fig.savefig(ROOT / ("timing_breakdown." + extension), dpi=200)
    plt.close(fig)


def plot(require_all):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    cases = read_cases(ROOT / "cases.json")
    rows = []
    for case in cases:
        result = Path(case["directory"]) / "measurement.json"
        if result.is_file():
            row = json.loads(result.read_text())
            if any(row[key] != value for key, value in case.items()):
                raise ValueError("Result metadata mismatch: " + str(result))
            rows.append(row)
    print("{}/{} verified timings".format(len(rows), len(cases)), flush=True)
    if rows:
        fields = list(rows[0])
        with (ROOT / "scaling.csv").open("w", newline="") as stream:
            writer = csv.DictWriter(stream, lineterminator='\n', fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        fig, ax = plt.subplots(figsize=(8, 5))
        for (size, (length, width, _)), color in zip(SIZES.items(), ("C0", "C1", "C2")):
            for mode, style in zip(MODES, ("o-", "s--")):
                data = sorted((row["ranks"], row["seconds"]) for row in rows
                              if (row["size"], row["mode"]) == (size, mode))
                if data:
                    label = f"{length}×{width}×{width}, " + ("coupled" if mode == "coupled" else "uncoupled")
                    ax.loglog(*zip(*data), style, color=color, label=label)
        ax.set_xticks(RANKS, [str(rank) for rank in RANKS])
        ax.set_xlabel("MPI ranks")
        ax.set_ylabel("Runtime for 5,000 MD steps (s)")
        if len(rows) < len(cases):
            ax.set_title("EQ strong scaling ({}/{} cases complete)".format(len(rows), len(cases)))
        ax.grid(True, which="major", alpha=0.3)
        ax.legend(ncol=2, fontsize=8)
        fig.tight_layout()
        for extension in ("pdf", "png"):
            fig.savefig(ROOT / ("scaling." + extension), dpi=200)
        plt.close(fig)
    if require_all and len(rows) != len(cases):
        raise SystemExit("Missing verified timings")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["check", "check-equilibration", "plot", "partial"])
    parser.add_argument("mode", nargs="?", choices=MODES)
    args = parser.parse_args()
    if args.command == "check":
        directory = Path.cwd()
        manifest = SMOKE if SMOKE in directory.parents else ROOT
        records = read_cases(manifest / "cases.json")
        case = next(case for case in records if Path(case["directory"]) == directory)
        if args.mode != case["mode"]:
            raise ValueError("Requested mode differs from the case specification")
        result = check_case(directory, case)
        Path("measurement.tmp").write_text(json.dumps(result, indent=2) + "\n")
        Path("measurement.tmp").replace("measurement.json")
    elif args.command == "check-equilibration":
        check_equilibration()
    else:
        plot(args.command == "plot")


if __name__ == "__main__":
    main()
