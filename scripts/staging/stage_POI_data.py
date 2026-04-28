import pandas as pd
from pathlib import Path

folder = Path("src/Building_Data/VA_MD_data2")
files = list(folder.glob("*.parquet"))

data = pd.concat((pd.read_parquet(f) for f in files), ignore_index=True)

data.to_csv('src/Building_Data/MD_VA_POI_dataset3.csv',index=False)