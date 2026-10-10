import sys
import os
import time
import tracemalloc
import pandas as pd
import joblib
import numpy as np
from search import Search
from keras.models import load_model
import subprocess

# Entry point for both ML and A2A search execution

def run_search_mode(graph_path, algorithm):
    if not os.path.isfile(graph_path):
        print("Graph file not found. Attempting to generate with edges.py...")
        filename = os.path.basename(graph_path)
        datetime_str = filename.replace("scats_graph_", "").replace(".txt", "")
        date_part, time_part = datetime_str.split("_")
        time_part = time_part.replace("-", ":")
        datetime_str = f"{date_part} {time_part}"

        print(f"Generating graph for datetime: {datetime_str}")
        subprocess.run(["python", "edges.py"], input=f"{datetime_str}\n", text=True)
        if not os.path.isfile(graph_path):
            print("Failed to generate graph file.")
            sys.exit(1)

    nodes = {}
    edges = {}
    origin = None
    destinations = []

    with open(graph_path, "r") as file:
        section = None
        for line in file:
            line = line.strip()
            if not line:
                continue
            if line.startswith("Nodes:"):
                section = "nodes"
                continue
            elif line.startswith("Edges:"):
                section = "edges"
                continue
            elif line.startswith("Origin:"):
                section = "origin"
                continue
            elif line.startswith("Destinations:"):
                section = "destinations"
                continue

            if section == "nodes":
                node_id, coords = line.split(": ")
                x, y = coords.strip("()").split(",")
                nodes[int(node_id.strip())] = (float(x), float(y))
            elif section == "edges":
                edge_part, weight = line.split(": ")
                from_to = edge_part.strip("()").split(",")
                from_node = int(from_to[0])
                to_node = int(from_to[1])
                edges[(from_node, to_node)] = int(float(weight))
            elif section == "origin":
                origin = int(line.strip())
            elif section == "destinations":
                dest_list = line.strip().split(";")
                destinations = [int(x.strip()) for x in dest_list]

    search = Search()
    search.nodes = nodes
    search.edges = edges
    if origin is None:
        raise ValueError("Graph file is missing an origin.")
    search.origin = origin  # type: ignore[assignment]
    search.destinations = destinations

    start = time.perf_counter()
    tracemalloc.start()
    search.algoritm_selection(algorithm)
    final_path = getattr(search, "final_path", None)
    if final_path:
        print(f"{final_path[-1]} {len(final_path)}")
        print(" ".join(str(n) for n in final_path))
    else:
        print("No path found.")

    end = time.perf_counter()
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print("Time taken:", end - start, "seconds")
    print("Memory usage:", current, "bytes")
    print("Memory peak usage:", peak, "bytes")

def run_prediction_mode(model_type):
    df = pd.read_csv("data/Data_2006/final_data/train.csv")
    df["Flow"] = pd.to_numeric(df["Flow"], errors="coerce")
    df.dropna(inplace=True)
    values = df["Flow"].to_numpy().reshape(-1, 1)

    scaler_path = f"model/{model_type}/scaler.npy"
    model_path = f"model/{model_type}/model.keras" if model_type != "xgboost" else f"model/{model_type}/model.pkl"

    scaler = np.load(scaler_path, allow_pickle=True).item()
    scaled = scaler.transform(values)

    def create_sequences(data, n_steps=5):
        X = []
        for i in range(n_steps, len(data)):
            X.append(data[i - n_steps:i])
        return np.array(X)

    X = create_sequences(scaled)
    if model_type in ["lstm", "gru"]:
        X = X.reshape((X.shape[0], X.shape[1], 1))
        model = load_model(model_path)
        preds = model.predict(X).flatten()
    elif model_type == "xgboost":
        model = joblib.load(model_path)
        X = X.reshape((X.shape[0], X.shape[1]))
        preds = model.predict(X)
    else:
        raise ValueError("Unsupported model type")

    preds_rescaled = scaler.inverse_transform(preds.reshape(-1, 1)).flatten()
    result_df = df.iloc[5:].copy()
    result_df["Predicted Flow"] = preds_rescaled
    os.makedirs(f"model/{model_type}", exist_ok=True)
    result_df.to_csv(f"model/{model_type}/prediction.csv", index=False)
    print(f"Prediction saved to model/{model_type}/prediction.csv")

if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1].endswith(".txt"):
        run_search_mode(sys.argv[1], sys.argv[2])
    elif len(sys.argv) == 2 and sys.argv[1] in ["lstm", "gru", "xgboost"]:
        run_prediction_mode(sys.argv[1])
    else:
        print("Usage:")
        print("  python main.py scats_graph_exports/scats_graph_*.txt Astar")
        print("  python main.py lstm | gru | xgboost")
        sys.exit(1)
