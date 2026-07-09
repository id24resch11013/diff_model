import os
import subprocess
import sys

os.makedirs("data/fragments_smi", exist_ok=True)

conformer_sdf_path = "data/conformers/conformers_Fe.sdf"
fragment_txt_path = "data/fragments_smi/frag_Fe.txt"

result=subprocess.run(
    [
        sys.executable,
        "utils/prepare_data_from_sdf.py",
        "--sdf_path",
        conformer_sdf_path,
        "--output_path",
        fragment_txt_path,
        "--verbose",
    ],
    #check=True,
    capture_output = True,
    text = True,
)

print(result.stdout)
print(result.stderr)
