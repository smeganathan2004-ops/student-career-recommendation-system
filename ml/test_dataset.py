import pandas as pd

data = pd.read_csv("career_dataset.csv")

print(data.head())
print("\nDataset Shape:")
print(data.shape)

print("\nCareer Values:")
print(data["Career"].value_counts())