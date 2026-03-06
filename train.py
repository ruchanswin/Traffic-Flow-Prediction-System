import os
import argparse
import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from xgboost import XGBRegressor
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, GRU, Dense, Input
from tensorflow.keras.callbacks import EarlyStopping

# Prepare supervised data (X, y) from sequence
def create_sequences(data, n_steps=5):
    X, y = [], []
    for i in range(n_steps, len(data)):
        X.append(data[i - n_steps:i])
        y.append(data[i])
    return np.array(X), np.array(y)

# Build LSTM or GRU model
def build_rnn(model_type, input_shape):
    model = Sequential()
    model.add(Input(shape=input_shape))
    if model_type == "lstm":
        model.add(LSTM(64, activation='relu'))
    elif model_type == "gru":
        model.add(GRU(64, activation='relu'))
    model.add(Dense(1))
    model.compile(optimizer='adam', loss='mse')
    return model

# Train model and save
def train_model(model_type):
    df = pd.read_csv("data/Data_2006/final_data/train.csv")
    df["Flow"] = pd.to_numeric(df["Flow"], errors="coerce")
    df.dropna(inplace=True)

    values = df["Flow"].values.reshape(-1, 1)
    scaler = MinMaxScaler()
    scaled = scaler.fit_transform(values)

    if model_type in ["lstm", "gru"]:
        X, y = create_sequences(scaled)
        X = X.reshape((X.shape[0], X.shape[1], 1))
        model = build_rnn(model_type, (X.shape[1], 1))
        history = model.fit(
            X, y,
            validation_split=0.1,
            epochs=30,
            batch_size=32,
            verbose=1,
            callbacks=[EarlyStopping(monitor='val_loss', patience=3)]
        )
        os.makedirs(f"model/{model_type}", exist_ok=True)
        model.save(f"model/{model_type}/model.keras")
        np.save(f"model/{model_type}/scaler.npy", scaler)
        pd.DataFrame(history.history).to_csv(f"model/{model_type}/loss.csv", index=False)
        print(f"{model_type.upper()} model saved to model/{model_type}/")
    elif model_type == "xgboost":
        X, y = create_sequences(scaled)
        X = X.reshape((X.shape[0], X.shape[1]))  # flatten for XGBoost
        model = XGBRegressor(n_estimators=100, max_depth=5)
        model.fit(X, y)
        os.makedirs("model/xgboost", exist_ok=True)
        import joblib
        joblib.dump(model, "model/xgboost/model.pkl")
        np.save("model/xgboost/scaler.npy", scaler)
        print("XGBoost model saved to model/xgboost/")
    else:
        raise ValueError("Unsupported model type")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", choices=["lstm", "gru", "xgboost"], required=True, help="Model type")
    args = parser.parse_args()
    train_model(args.model)