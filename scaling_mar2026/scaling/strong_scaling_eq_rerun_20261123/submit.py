"""Submit once per case and record each Slurm dependency."""
import json
from pathlib import Path
import subprocess

from analyze import read_cases
from prepare import ROOT, SMOKE

MANIFEST = ROOT / "jobs.json"


def main():
    jobs = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}

    def submit(key, directory, script, ranks, minutes, *args, dependency=None):
        if key in jobs:
            return jobs[key]["job_id"]
        nodes = max(1, ranks // 128)
        per_node = ranks // nodes
        command = [
            "sbatch", "--parsable", "--account=eu-26-2", "--partition=qgpu",
            "--job-name=eq_" + key.replace("/", "_"), f"--nodes={nodes}",
            f"--ntasks={ranks}", f"--ntasks-per-node={per_node}", "--cpus-per-task=1",
            f"--gpus-per-node={max(1, per_node // 16)}", f"--time={minutes}",
            "--output=slurm-%j.out", "--error=slurm-%j.err",
        ]
        if dependency:
            command.extend(["--dependency=" + dependency, "--kill-on-invalid-dep=yes"])
        command.extend([str(ROOT / script), str(ROOT), *args])
        response = subprocess.check_output(command, cwd=directory, universal_newlines=True)
        job = response.strip().split(";")[0]
        if not job.isdigit():
            raise ValueError("Unrecognized sbatch response: " + response)
        jobs[key] = {"job_id": job, "directory": str(directory), "dependency": dependency}
        temporary = MANIFEST.with_suffix(".tmp")
        temporary.write_text(json.dumps(jobs, indent=2) + "\n")
        temporary.replace(MANIFEST)
        print(job, key, dependency or "", flush=True)
        return job

    md_jobs = {}
    smoke_jobs = {}
    for case in read_cases(SMOKE / "cases.json"):
        size, mode = case["size"], case["mode"]
        dependency = "afterok:" + md_jobs[size] if size in md_jobs else None
        smoke_jobs[size, mode] = submit("smoke/{}/{}".format(size, mode),
                                        Path(case["directory"]), "run.sh", 32, 15, mode,
                                        dependency=dependency)
    last = {}
    benchmark_ids = []
    for case in read_cases(ROOT / "cases.json"):
        size, mode, ranks = case["size"], case["mode"], case["ranks"]
        gate = "afterok:" + ":".join(smoke_jobs[size, mode] for mode in ("coupled", "nocoup"))
        if (size, mode) in last:
            gate += ",afterany:" + last[size, mode]
        low_rank_wall = {"small": 20, "medium": 40, "largest": 90}
        minutes = low_rank_wall[size] if ranks == 32 else max(15, low_rank_wall[size] // 2)
        job = submit("run/{}/{}/{}".format(size, mode, ranks), Path(case["directory"]),
                     "run.sh", ranks, minutes, mode, dependency=gate)
        last[size, mode] = job
        benchmark_ids.append(job)

    submit("plot", ROOT, "analyze.sh", 1, 10, dependency="afterany:" + ":".join(benchmark_ids))


if __name__ == "__main__":
    main()
