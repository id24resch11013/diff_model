import os
import sys
import subprocess
import itertools
from tqdm import tqdm
import pandas as pd
import rdkit.Chem.AllChem as Chem
from rdkit.Chem import AllChem

# 1. Load the Fe MOFs data
df_info = pd.read_csv('Pure_Fe_MOFs_with_MOFids.csv')
df_info = df_info.dropna(subset=['MOFid'])
df_info = df_info[~df_info.MOFid.str.contains('ERROR')]
df_info = df_info[~df_info.MOFid.str.contains('NA')]

# 2. Define metal elements to distinguish nodes from linkers
metal_eles = ['Zn', 'Cu', 'Mn', 'Zr', 'Co', 'Ni', 'Fe', 'Cd', 'Pb', 'Al', 'Mg', 'V',
          'Tb', 'Eu', 'Sm', 'Tm', 'Gd', 'Nd', 'Dy', 'La', 'Ba', 'Ga', 'In',
          'Ti', 'Be', 'Ce', 'Li', 'Pd', 'Na', 'Er', 'Ho', 'Yb', 'Ag', 'Pr',
          'Cs', 'Mo', 'Lu', 'Ca', 'Pt', 'Ge', 'Sc', 'Hf', 'Cr', 'Bi', 'Rh',
          'Sn', 'Ir', 'Nb', 'Ru', 'Th', 'As', 'Sr']

metal_nodes = []
organic_linkers = []
for mofid in tqdm(df_info.MOFid, desc="Parsing MOFids"):
    sbus = mofid.split()[0].split('.')
    nodes = [c for c in sbus if 'Fe' in c]
    linkers = [c for c in sbus if 'Fe' not in c]

    metal_nodes.append(nodes[0] if nodes else None)
    organic_linkers.append(linkers if linkers else [])

df_info['metal_node'] = metal_nodes
df_info['organic_linker'] = organic_linkers


# 3. Create necessary output directories
os.makedirs('data/conformers', exist_ok=True)
os.makedirs('data/data_by_node', exist_ok=True)
os.makedirs('data/fragments_smi', exist_ok=True)

# 4. Clean node names to generate folder/file friendly names
df_info['node_clean'] = df_info['metal_node'].str.replace('[','', regex=False).str.replace(']','', regex=False).str.replace('(','', regex=False).str.replace(')','', regex=False)
unique_nodes = df_info['node_clean'].dropna().unique()
print("\nDetected unique Fe node names:", unique_nodes)

# 5. Process organic linkers per node
for node_name in unique_nodes:
    if not node_name:
        continue
    print(f'\n--- Processing Node: {node_name} ---')
    df_node = df_info[df_info.node_clean == node_name]

    # Save split node information
    df_node.to_csv(f'data/data_by_node/{node_name}.csv', index=False)

    # Gather unique linker SMILES
    all_smiles = list(itertools.chain(*df_node['organic_linker']))
    all_smiles_unique = list(pd.Series(all_smiles).unique())
    print(f'Total linkers: {len(all_smiles)} (Unique: {len(all_smiles_unique)})')

    if len(all_smiles_unique) == 0:
        print(f"Skipping node {node_name} because no organic linkers were found.")
        continue

    # Conformer generation to SDF
    conformer_sdf_path = f'data/conformers/conformers_{node_name}.sdf'
    if not os.path.isfile(conformer_sdf_path):
        print("Generating 3D conformers...")
        writer = Chem.SDWriter(conformer_sdf_path)
        for smile in tqdm(all_smiles_unique):
            try:
                mol = Chem.AddHs(Chem.MolFromSmiles(smile))
                AllChem.EmbedMultipleConfs(mol, numConfs=1)
                for cid in range(mol.GetNumConformers()):
                    writer.write(mol, confId=cid)
            except:
                pass
        writer.close()
    
    # Generate fragment SMILES for DiffLinker input
    frag_txt_path = f'data/fragments_smi/frag_{node_name}.txt'
    if not os.path.isfile(frag_txt_path):
        print("Running fragmentation...")
        subprocess.run(f'{sys.executable} utils/prepare_data_from_sdf.py --sdf_path {conformer_sdf_path} --output_path {frag_txt_path} --verbose', shell=True)

print("\nStep 1 Complete!")
