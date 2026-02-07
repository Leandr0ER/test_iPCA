import os
import pandas as pd
import json
import io
import requests

url = "https://archive.ics.uci.edu/ml/machine-learning-databases/ecoli/ecoli.data"

response = requests.get(url)
df = pd.read_csv(io.StringIO(response.text), sep=r'\s+', header=None, names=[
    "name", "mcg", "gvh", "lip", "chg", "aac", "alm1", "alm2", "class"
])

df_final = df.drop(columns=['name'])

ecoli_json = df_final.to_dict(orient='records')

output_path = os.path.join(os.path.dirname(__file__), 'ecoli.json')
os.makedirs(os.path.dirname(output_path), exist_ok=True)
with open(output_path, 'w') as f:
    json.dump(ecoli_json, f, indent=2)

print(f"File {output_path} generated with {len(ecoli_json)} records.")