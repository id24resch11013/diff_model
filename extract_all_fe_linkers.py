import pandas as pd

# Load the Fe MOFs data
df_info = pd.read_csv('Pure_Fe_MOFs_with_MOFids.csv')
df_info = df_info.dropna(subset=['MOFid'])
df_info = df_info[~df_info.MOFid.str.contains('ERROR')]
df_info = df_info[~df_info.MOFid.str.contains('NA')]

records = []
for idx, row in df_info.iterrows():
    mofid = row['MOFid']
    filename = row['filename']
    sbus = mofid.split()[0].split('.')
    
    # Metal node has 'Fe', organic linkers do not
    nodes = [c for c in sbus if 'Fe' in c]
    linkers = [c for c in sbus if 'Fe' not in c]
    
    node = nodes[0] if nodes else None
    for linker in linkers:
        records.append({
            'mof_filename': filename,
            'metal_node': node,
            'linker_SMILES': linker
        })

# Create dataframe and save to CSV
df_out = pd.DataFrame(records)
df_out.to_csv('data/all_fe_linkers.csv', index=False)
print(f"Successfully extracted {len(df_out)} linkers from {len(df_info)} Fe-MOFs and saved to data/all_fe_linkers.csv")
