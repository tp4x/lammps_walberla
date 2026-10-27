#!/usr/bin/env python3
import re
from pathlib import Path

# Folder name example: node001_ngpus8_ncpus8
FOLDER_RE = re.compile(r"^node(?P<nodes>\d+)_ngpus(?P<ngpus>\d+)_ncpus(?P<ncpus>\d+)$")

# Line example:
# Performance: ... 176.941 Matom-step/s
MATOM_RE = re.compile(r"Matom-step/s", re.IGNORECASE)
MATOM_VAL_RE = re.compile(r"([0-9]+(?:\.[0-9]+)?)\s*Matom-step/s", re.IGNORECASE)

# Line example:
# Total wall time: 0:00:33
WALL_RE = re.compile(r"Total wall time:\s*(\d+):(\d+):(\d+)\s*$", re.IGNORECASE)

def hms_to_seconds(h: int, m: int, s: int) -> int:
    return h * 3600 + m * 60 + s

def parse_output(out_path: Path):
    text = out_path.read_text(errors="replace").splitlines()

    matom = None
    wall_hms = None
    wall_seconds = None

    for line in text:
        # Matom-step/s (usually on the Performance line)
        if matom is None and MATOM_RE.search(line):
            m = MATOM_VAL_RE.search(line)
            if m:
                matom = float(m.group(1))

        # Total wall time
        if wall_hms is None:
            w = WALL_RE.search(line)
            if w:
                h, mi, s = map(int, w.groups())
                wall_seconds = hms_to_seconds(h, mi, s)
                wall_hms = f"{h}:{mi:02d}:{s:02d}"

        if matom is not None and wall_hms is not None:
            break

    return matom, wall_hms, wall_seconds

def main():
    base = Path(".")  # run this script from the directory containing nodeXXX_* folders

    matom_rows = []
    wall_rows = []

    for p in sorted(base.iterdir()):
        if not p.is_dir():
            continue

        m = FOLDER_RE.match(p.name)
        if not m:
            continue

        nodes = int(m.group("nodes"))
        gpus_per_node = int(m.group("ngpus"))
        total_gpus = nodes * gpus_per_node

        out_path = p / "output.out"
        if not out_path.exists():
            print(f"WARNING: missing {out_path}")
            continue

        matom, wall_hms, wall_seconds = parse_output(out_path)

        if matom is None:
            print(f"WARNING: couldn't parse Matom-step/s in {out_path}")
        else:
            matom_rows.append((nodes, total_gpus, matom))

        if wall_hms is None:
            print(f"WARNING: couldn't parse wall time in {out_path}")
        else:
            wall_rows.append((nodes, total_gpus, wall_hms, wall_seconds))

    # sort by nodes (then gpus)
    matom_rows.sort(key=lambda x: (x[0], x[1]))
    wall_rows.sort(key=lambda x: (x[0], x[1]))

    # Write outputs
    with open("matom_steps.txt", "w") as f:
        f.write("# nodes total_gpus Matom-step/s\n")
        for nodes, total_gpus, matom in matom_rows:
            f.write(f"{nodes} {total_gpus} {matom:.6f}\n")

    with open("wall_time.txt", "w") as f:
        f.write("# nodes total_gpus wall_time(H:MM:SS) wall_time_seconds\n")
        for nodes, total_gpus, wall_hms, wall_seconds in wall_rows:
            f.write(f"{nodes} {total_gpus} {wall_hms} {wall_seconds}\n")

    print("Wrote matom_steps.txt and wall_time.txt")

if __name__ == "__main__":
    main()
