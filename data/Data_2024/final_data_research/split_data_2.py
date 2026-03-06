import pandas as pd

# Load original data
df = pd.read_csv("data/Data_2024/final_data_research/merged_scats_data_2024.csv")

# Split sequentially: 70% train, 15% test, 15% valid
total_len = len(df)
train_end = int(total_len * 0.7)
test_end = int(total_len * 0.85)

train = df.iloc[:train_end]
test = df.iloc[train_end:test_end]
valid = df.iloc[test_end:]

# Save outputs
train.to_csv("data/Data_2024/final_data_research/train.csv", index=False)
test.to_csv("data/Data_2024/final_data_research/test.csv", index=False)
valid.to_csv("data/Data_2024/final_data_research/valid.csv", index=False)

print("Data split sequentially and saved to train.csv, test.csv, valid.csv")
