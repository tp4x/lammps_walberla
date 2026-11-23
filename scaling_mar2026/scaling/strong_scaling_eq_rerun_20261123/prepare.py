"""Generate the benchmark and smoke inputs from the canonical setup."""
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WORKSPACE = ROOT.parents[1]
MAIN = WORKSPACE / "main"
SMOKE = ROOT / "smoke"
PREVIOUS = WORKSPACE / "tests/scaling_eq_current_smoke_20261121"
RANKS = (32, 64, 128, 256, 512, 1024, 2048)
SIZES = {
    "small": (160, 32, 188.57141285714283),
    "medium": (240, 48, 188.58143809523813),
    "largest": (320, 64, 188.57368999999997),
}
MODES = ("coupled", "nocoup")


def prepare_case(directory, size, mode, ranks, warmup, timed):
    length, width, pressure = SIZES[size]
    directory.mkdir(parents=True, exist_ok=True)
    for name in ("input.py", "parameters.py", "loadmodules.sh", "box.yaml"):
        shutil.copy2(MAIN / name, directory / name)
    box = (directory / "box.yaml").read_text()
    for axis, extent in zip("xyz", (length, width, width)):
        box = re.sub(r"({}hi: )[^\n]+".format(axis), r"\g<1>" + str(extent), box)
    (directory / "box.yaml").write_text(box)

    parameters = directory / "parameters.py"
    source = parameters.read_text()
    settings = {
        "Ny": width,
        "data_file": '"equilibrated.data"',
        "pressure_md_measured": pressure,
        "steps": timed,
        "out": min(warmup, 500),
    }
    for name, value in settings.items():
        source, count = re.subn(r"^{} = .*$".format(name), "{} = {}".format(name, value),
                                source, flags=re.MULTILINE)
        if count != 1:
            raise ValueError("Missing canonical parameter " + name)
    parameters.write_text(source)

    input_script = directory / "input.py"
    source = input_script.read_text()
    source = re.sub(r"^(?:velocity +all zero linear|dump(?:_modify)? +d1 .*)\n", "",
                    source, flags=re.MULTILINE)
    source = source.replace("run             {p.steps}",
                            "run             {}\nrun             {{p.steps}} pre no".format(warmup))
    input_script.write_text(source)

    seed = (WORKSPACE / "tests/us_nmd20_long_20261118/equilibrated.data"
            if size == "small" else PREVIOUS / "md" / size / "equilibrated.data")
    (directory / "equilibrated.data").symlink_to(seed)
    return {
        "directory": str(directory), "size": size, "box": [length, width, width],
        "mode": mode, "ranks": ranks, "nodes": max(1, ranks // 128),
        "warmup": warmup, "timed": timed, "seed": str(seed),
        "particles": 3 * (length - 18) * width**2,
    }


def prepare_equilibration(size):
    length, width, pressure = SIZES[size]
    directory = SMOKE / "md" / size
    directory.mkdir(parents=True, exist_ok=True)
    shutil.copy2(MAIN / "loadmodules.sh", directory / "loadmodules.sh")
    count = 3 * (length - 18) * width**2
    (directory / "in.equilibration").write_text(f"""units lj
boundary p p p
atom_style atomic
comm_modify vel yes
region fluid block 9 {length - 9} 0 {width} 0 {width} units box
create_box 1 fluid
create_atoms 1 random {count} 319871 NULL
mass 1 1.0
velocity all create 1.0 379337 mom yes dist gaussian
pair_style dpd 1.0 1.0 12345
pair_coeff * * 209.6 4.5 1.0
neighbor 0.4 bin
neigh_modify delay 0 every 1
fix integrator all nve
timestep {1 / (50 * pressure**0.5):.17g}
thermo 250
thermo_style custom step atoms temp press pe
run 10000
set group all image 0 0 0
change_box all x final 0 {length} boundary f p p
write_data equilibrated.data.tmp nocoeff
""")
    return directory


def main():
    runs, smoke = [], []
    for size in SIZES:
        for mode in MODES:
            smoke.append(prepare_case(SMOKE / size / mode, size, mode, 32, 200, 300))
            for ranks in RANKS:
                directory = ROOT / "runs" / size / mode / ("ranks%04d" % ranks)
                runs.append(prepare_case(directory, size, mode, ranks, 5000, 5000))
    for path, records in ((ROOT / "cases.json", runs), (SMOKE / "cases.json", smoke)):
        path.write_text(json.dumps(records, indent=2) + "\n")


if __name__ == "__main__":
    main()
