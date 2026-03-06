import pandas as pd

# Load original data
df = pd.read_csv("data/Data_2006/final_data/processed_data.csv")

# Split sequentially: 70% train, 15% test, 15% valid
total_len = len(df)
train_end = int(total_len * 0.7)
test_end = int(total_len * 0.85)

train = df.iloc[:train_end]
test = df.iloc[train_end:test_end]
valid = df.iloc[test_end:]

# Save outputs
train.to_csv("data/Data_2006/final_data/train.csv", index=False)
test.to_csv("data/Data_2006/final_data/test.csv", index=False)
valid.to_csv("data/Data_2006/final_data/valid.csv", index=False)

print("Data split sequentially and saved to train.csv, test.csv, valid.csv")
