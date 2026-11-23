"""Make an editable notebook carrying the same figure source as visualize.py."""
import json
from pathlib import Path

root = Path(__file__).resolve().parent
text = (root/"visualize.py").read_text().split('if __name__ == "__main__":')[0]
text = text.replace('mpl.use("Agg")\n', '')
helpers, rest = text.split("def static_figure")
static, animated = rest.split("def animation")

def markdown(source):
    return dict(cell_type="markdown", metadata={}, source=source)

def code(source):
    return dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=source)

cells = [
    markdown("# Standalone DPD–OBMD equilibrium\n\n"
             "Load the portable archive next to this notebook. The axial density comes from "
             "the central and buffer regions of the uncoupled test. The bottom of the GIF "
             "shows cumulative insertions and deletions at the recorded ledger cadence."),
    code(helpers + '\nroot = Path.cwd()\ndata = np.load(root / "obmd_equilibrium_data.npz")'),
    markdown("## Equilibrium diagnostics\nThe discard_fraction parameter controls which density "
             "frames go into the average. Edit PALETTE or the figure function for alternate styling."),
    code('def static_figure' + static + '\nstatic_figure(data, root / "obmd_equilibrium.png", '
         'discard_fraction=0.5)\nfrom IPython.display import Image as DisplayImage, display\n'
         'display(DisplayImage(filename=str(root / "obmd_equilibrium.png")))'),
    markdown("## Density and particle exchange over time\nSet target to 605, 1050 or 1450."),
    code('def animation' + animated + '\nanimation(data, root / "obmd_density_equilibration.gif", '
         'target=1450)\ndisplay(DisplayImage(filename=str(root / "obmd_density_equilibration.gif")))'),
]
notebook = {"cells": cells, "metadata": {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python"}},
    "nbformat": 4, "nbformat_minor": 2}
(root/"obmd_equilibrium.ipynb").write_text(json.dumps(notebook, indent=1) + "\n")
