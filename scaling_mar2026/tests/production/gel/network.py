"""Create a disordered, connected polymer slab in a DPD solvent snapshot."""
import os
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import minimum_spanning_tree
from scipy.spatial import cKDTree

source, output = map(Path, sys.argv[1:3])
width = float(sys.argv[3]) if len(sys.argv) == 4 else 24.0
if not 0 < width <= 48:
    raise ValueError('Gel width must be in (0, 48]')
lines = source.read_text().splitlines()
begin = next(i for i,line in enumerate(lines) if line.startswith("Atoms"))
end = lines.index("Velocities")
atoms = [line.split() for line in lines[begin+1:end] if line.strip()]
xyz = np.array([row[2:5] for row in atoms], float)
rng = np.random.default_rng(9907)
pool = np.flatnonzero(abs(xyz[:,0]-120) < width/2)
density_factor = float(os.environ.get("GEL_POLYMER_FACTOR", "1"))
if not np.isfinite(density_factor) or density_factor <= 0:
    raise ValueError("GEL_POLYMER_FACTOR must be finite and positive")
chosen = rng.choice(pool,round(2925*width/24*density_factor),replace=False)
points = xyz[chosen]
box = np.array([240,10,10])
pairs = cKDTree(points,boxsize=box).query_pairs(1.45,output_type="ndarray")
delta = points[pairs[:,1]]-points[pairs[:,0]]
delta -= box*np.rint(delta/box)
length = np.linalg.norm(delta,axis=1)
cost = length*rng.uniform(.75,1.25,len(length))
i,j = pairs.T
graph = coo_matrix((cost,(i,j)),shape=(len(points),len(points))).tocsr()
tree = minimum_spanning_tree(graph).tocoo()
assert tree.nnz == len(points)-1, "Candidate graph is disconnected"
edges = set(zip(tree.row,tree.col))
degree = np.bincount(np.r_[tree.row,tree.col],minlength=len(points))
for idx in np.argsort(cost):
    a,b = pairs[idx]
    if (degree[a] < 2 or degree[b] < 2) and (a,b) not in edges:
        edges.add((a,b))
        degree[[a,b]] += 1
for idx in rng.permutation(len(pairs)):
    if len(edges) >= round(3500*width/24*density_factor):
        break
    a,b = pairs[idx]
    if degree[a] < 6 and degree[b] < 6 and (a,b) not in edges:
        edges.add((a,b))
        degree[[a,b]] += 1

# A cycle that winds around the periodic box keeps the network spanning
# that transverse direction without pins or a lattice template.
neighbors = [[] for _ in points]
for a,b in edges:
    image = np.rint((points[b]-points[a])/box).astype(int)
    neighbors[a].append((b,image))
    neighbors[b].append((a,-image))
offset = {0:np.zeros(3,dtype=int)}
stack = [0]
windings = []
while stack:
    a = stack.pop()
    for b,image in neighbors[a]:
        candidate = offset[a] + image
        if b in offset:
            windings.append(candidate-offset[b])
        else:
            offset[b] = candidate
            stack.append(b)
assert np.linalg.matrix_rank(np.asarray(windings)[:,1:]) == 2

used = set(chosen)
with output.open("w") as f:
    f.write(f"Random solvated network\n\n{len(atoms)} atoms\n{len(edges)} bonds\n"
            "2 atom types\n1 bond types\n\n0 240 xlo xhi\n0 10 ylo yhi\n0 10 zlo zhi\n"
            "\nMasses\n\n1 1\n2 1\n\nAtoms # bond\n\n")
    for index,row in enumerate(atoms):
        tag,_,x,y,z,*_ = row
        polymer = index in used
        f.write(f"{tag} {int(polymer)} {1+int(polymer)} {x} {y} {z}\n")
    f.write("\n"+"\n".join(lines[end:])+"\n\nBonds\n\n")
    for index,(a,b) in enumerate(sorted(edges),1):
        f.write(f"{index} 1 {atoms[chosen[a]][0]} {atoms[chosen[b]][0]}\n")
bond_indices = np.asarray(sorted(edges))
direction = points[bond_indices[:,1]] - points[bond_indices[:,0]]
direction -= box*np.rint(direction/box)
direction /= np.linalg.norm(direction,axis=1)[:,None]
print(f"{len(used)} polymer beads; {len(edges)} bonds; minimum degree {degree.min()}")
print("Means of squared axial direction cosines:",np.mean(direction**2,axis=0))
