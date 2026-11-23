"""Create fresh, portable ARM scaling case directories."""
import argparse
import hashlib
import json
import shutil
from pathlib import Path

import prepare

SEEDS = {
    "small": "618b90276bed0aed9a31435ddf9b2ef59c82684461bae83bf1d786cead0123b6",
    "medium": "c42194a4fa52ea935bef106be84258ce009336d7a066830afb56ea9cda01d297",
    "largest": "282f0d28a1e9f02541a8822644246635baa37f4615a39f4cc62f570d68ef283f",
}


def digest(path):
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=Path, required=True,
                        help="Directory with small.data, medium.data and largest.data")
    parser.add_argument("--target", type=Path, required=True,
                        help="New campaign directory on the ARM filesystem")
    args = parser.parse_args()
    seeds = {}
    for size, expected in SEEDS.items():
        path = (args.seeds / (size + ".data")).resolve(strict=True)
        actual = digest(path)
        if actual != expected:
            raise ValueError(f"{path} SHA-256 {actual} differs from expected {expected}")
        seeds[size] = path
    target = args.target.resolve()
    target.mkdir(parents=True, exist_ok=False)
    for name in ("analyze.py", "prepare.py", "arm_run.sh"):
        shutil.copy2(Path(__file__).resolve().parent / name, target / name)
    runs, smoke = [], []
    for size in prepare.SIZES:
        for mode in prepare.MODES:
            configs = [(32, 200, 300, smoke, target / "smoke" / size / mode)]
            configs += [(rank, 5000, 5000, runs,
                         target / "runs" / size / mode / ("ranks%04d" % rank))
                        for rank in prepare.RANKS]
            for ranks, warmup, timed, records, directory in configs:
                case = prepare.prepare_case(directory, size, mode, ranks, warmup, timed)
                data = directory / "equilibrated.data"
                data.unlink()
                data.symlink_to(seeds[size])
                case["seed"] = str(seeds[size])
                records.append(case)
    (target / "smoke" / "cases.json").write_text(json.dumps(smoke, indent=2) + "\n")
    (target / "cases.json").write_text(json.dumps(runs, indent=2) + "\n")
    (target / "seed_sha256.json").write_text(json.dumps(SEEDS, indent=2) + "\n")
    print(f"Prepared {len(runs)} benchmark cases and {len(smoke)} smokes in {target}")


if __name__ == "__main__":
    main()
