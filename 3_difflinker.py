import os
import sys
import argparse
import subprocess

nodes = ['Fe']
# Automatically detect all nodes that have fragmented data available
#nodes = [d for d in os.listdir('data/fragments_all') if os.path.isdir(os.path.join('data/fragments_all', d))]
print(f"Detected nodes for DiffLinker: {nodes}")

for n_atoms in [11]:
# change to the line below to reproduce paper result
# for n_atoms in range(5,11):
    print(f'Sampling {n_atoms} atoms...')
    for node in nodes:
        if node != 'V':
            print(f'Now on node: {node}')
            OUTPUT_DIR = f'output/n_atoms_{n_atoms}/{node}'
            os.makedirs(OUTPUT_DIR,exist_ok=True)
            subprocess.run(f'{sys.executable} -W ignore utils/difflinker_sample_and_analyze.py --linker_size {n_atoms} --fragments data/fragments_all/{node}/hMOF_frag.sdf --model models/geom_difflinker.ckpt --output {OUTPUT_DIR} --n_samples 200',shell=True)
            # change to the line below to reproduce paper result
            #subprocess.run(f'{sys.executable} -W ignore utils/difflinker_sample_and_analyze.py --linker_size {n_atoms} --fragments data/fragments_all/{node}/hMOF_frag.sdf --model models/geom_difflinker.ckpt --output {OUTPUT_DIR} --n_samples 20',shell=True)
