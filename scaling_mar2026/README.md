# To create the folders with the simulation and slurm scripts:
bash run_scaling.sh

# To get *.txt files of wall time and matom-step/s:
python3 analyze.py

# To create plots of the results based on the txt files:
python3 plot_scaling.py
