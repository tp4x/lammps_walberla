"""Render the editable plotting notebooks without requiring Jupyter."""
import argparse
import json
import os
from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("cases", nargs="*", default=["equilibrium","shear","ultrasound"])
args = parser.parse_args()
root = Path(__file__).resolve().parent
for case in args.cases:
    os.chdir(root/case)
    notebook = Path("analysis.ipynb")
    scope = {}
    for cell in json.loads(notebook.read_text())["cells"]:
        if cell["cell_type"] == "code":
            code = "".join(cell["source"])
            # Notebook-only environment setup is handled by the caller here.
            if code.lstrip().startswith("!"):
                continue
            exec(compile(code,str(notebook),"exec"),scope)
