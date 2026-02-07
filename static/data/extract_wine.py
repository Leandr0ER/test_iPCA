import pandas as pd
import json
import requests
import io

url = "https://archive.ics.uci.edu/ml/machine-learning-databases/wine/wine.data"

column_names = [
    "class", "alcohol", "malicAcid", "ash", "alcalinityOfAsh", 
    "magnesium", "totalPhenols", "flavanoids", "nonflavanoidPhenols", 
    "proanthocyanins", "colorIntensity", "hue", "od280od315OfDilutedWines", "proline"
]

response = requests.get(url)
df = pd.read_csv(io.StringIO(response.text), header=None, names=column_names)

df['class'] = df['class'].apply(lambda x: f"cultivar_{x}")

cols = [c for c in df.columns if c != 'class'] + ['class']
df = df[cols]

wine_json = df.to_dict(orient='records')

with open('wine.json', 'w') as f:
    json.dump(wine_json, f, indent=2)

print(f"File wine.json generated with {len(wine_json)} records.")