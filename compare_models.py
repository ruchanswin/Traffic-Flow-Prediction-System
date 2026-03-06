import os
import pandas as pd
import matplotlib.pyplot as plt

def compare_predictions(data_path="data/Data_2006/final_data/train.csv", model_dir="model", output_dir="image"):
    # Load true data with Timestamp
    df = pd.read_csv(data_path)
    df["Flow"] = pd.to_numeric(df["Flow"], errors="coerce")
    df.dropna(inplace=True)
    timestamps = pd.to_datetime(df.iloc[5:]["Timestamp"])
    true_flow = df.iloc[5:]["Flow"].values

    # Restrict to last 1000 entries
    timestamps = timestamps[-1000:]
    true_flow = true_flow[-1000:]

    preds = {}
    for model_type in ["lstm", "gru", "xgboost"]:
        pred_path = os.path.join(model_dir, model_type, "prediction.csv")
        if os.path.exists(pred_path):
            pred_df = pd.read_csv(pred_path)
            preds[model_type.upper()] = pred_df["Predicted Flow"].values[-1000:]
        else:
            print(f"Missing prediction: {model_type}")

    if not preds:
        print("No prediction files found.")
        return

    os.makedirs(output_dir, exist_ok=True)

    # Plot comparison
    plt.figure(figsize=(14, 6))
    plt.plot(timestamps, true_flow, label="True", color="blue", linewidth=1.2)
    colors = {"LSTM": "red", "GRU": "green", "XGBOOST": "purple"}
    for model, values in preds.items():
        plt.plot(timestamps, values, label=model, color=colors.get(model, "gray"), linewidth=1.0)

    plt.title("Traffic Flow Prediction (Last 1000) - True vs LSTM/GRU/XGBoost")
    plt.xlabel("Timestamp")
    plt.ylabel("Flow")
    plt.legend()
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "comparison.png"), dpi=300)
    plt.close()
    print(f" Saved: {os.path.join(output_dir, 'comparison.png')}")

if __name__ == "__main__":
    compare_predictions()
