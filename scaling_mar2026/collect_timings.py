
#!/usr/bin/env python3

import numpy as np 
import os

a = os.listdir('./')
a = np.sort(a)

file0 = open('timing.txt', 'w')

for directory in a:
        if(directory.startswith('node')):
                nd = int(directory[4:7])
                nc = int(directory[13:16])
                filename = directory + '/log.lammps'
                if(os.path.isfile(filename)):
                        file1 = open(filename, 'r')
                        for line in file1:
                                linetmp = line.split()
                                if(len(linetmp) > 0):
                                        if(linetmp[0] == 'Performance:'):
                                                cnt = 0
                                                for item in linetmp:
                                                        if(item == 'timesteps/s,'): #necessary
                                                                spt = 1.0 / float(linetmp[cnt - 1])
                                                                file0.write(f'{nd} {nc} {spt}\n')
                                                        cnt += 1
file0.close()

os.system('cat timing.txt')

