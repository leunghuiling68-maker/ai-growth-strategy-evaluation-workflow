import pandas as pd

df = pd.read_csv("user_personalized_features.csv")

eval_df = df.sample(40, random_state=42)

eval_df.to_csv("eval_dataset_v1.csv", index=False)