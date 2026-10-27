xshift = 5.03919372900336

input_file = "dpd_8map_obmd.data"
output_file = "dpd_8map_obmd_shifted.data"

with open(input_file, "r") as f:
    lines = f.readlines()

out = []
in_atoms = False

for line in lines:
    stripped = line.strip()

    if stripped == "Atoms":
        in_atoms = True
        out.append(line)
        continue

    if in_atoms:
        if stripped == "":
            out.append(line)
            continue

        parts = stripped.split()

        # atomic style: id type x y z
        if len(parts) >= 5:
            atom_id = parts[0]
            atom_type = parts[1]
            x = float(parts[2]) + xshift
            y = float(parts[3])
            z = float(parts[4])

            out.append(f"{atom_id:>6} {atom_type:>5} {x:12.6f} {y:12.6f} {z:12.6f}\n")
        else:
            out.append(line)
    else:
        out.append(line)

with open(output_file, "w") as f:
    f.writelines(out)

print(f"Wrote {output_file}")