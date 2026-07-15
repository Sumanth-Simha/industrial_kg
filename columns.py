import pandas as pd

df = pd.read_csv("data/processed/relationships.csv")

print(df.columns.tolist())

print("\n")

print(df[['source_entity',
          'source_id',
          'relationship_type',
          'target_entity',
          'target_id']].head(30))