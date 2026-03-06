import pandas as pd
import osmnx as ox
import networkx as nx
import matplotlib.pyplot as plt
import os
import math
import sys
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

if len(sys.argv) < 4:
    print("Usage: python edges.py <origin> <destination> <model>")
    sys.exit(1)

origin_node = int(sys.argv[1])
destination_node = int(sys.argv[2])
model_name = sys.argv[3]

# Ensure export directory exists
os.makedirs("scats_graph_exports", exist_ok=True)
os.makedirs("static/images", exist_ok=True)

# Load average coordinates
df_coords = pd.read_csv("data/Data_2006/scats_data/scats_average_coords.csv")
df_coords = df_coords.dropna(subset=['lat', 'lon'])

# Load predicted flows
try: 
    df_pred = pd.read_csv("model/xgboost/prediction.csv")
    df_pred.rename(columns={"location": "SCATS Number"}, inplace=True)
    df_pred["Timestamp"] = pd.to_datetime(df_pred["Timestamp"])
except Exception as e:
    print("Failed to load prediction.csv:", e)
    sys.exit(1)

# Evaluate predictions against actuals
try:
    df_actual = pd.read_csv("data/Data_2006/final_data/train.csv")
    df_actual = df_actual.iloc[-len(df_pred):]
    mae = mean_absolute_error(df_actual["Flow"], df_pred["Predicted Flow"])
    rmse = mean_squared_error(df_actual["Flow"], df_pred["Predicted Flow"]) ** 0.5
    r2 = r2_score(df_actual["Flow"], df_pred["Predicted Flow"])
    print(f"\n Evaluation Metrics:\nMAE: {mae:.2f}\nRMSE: {rmse:.2f}\nR²: {r2:.3f}\n")
except Exception as e:
    print(" Evaluation failed:", e)

# Get inputs
if len(sys.argv) < 3:
    print("Usage: python edges.py <origin> <destination>")
    sys.exit(1)

origin_node = int(sys.argv[1])
destination_node = int(sys.argv[2])

all_timestamps = sorted(df_pred["Timestamp"].astype(str).unique())
chosen_timestamp = input("Type in a datetime (yyyy-mm-dd hh:mm:ss): ").strip()
if chosen_timestamp not in all_timestamps:
    print("Invalid datetime. Please check your input and try again.")
    sys.exit(1)
print(f"Using timestamp: {chosen_timestamp}")

# Road network + snap coords
G = ox.graph_from_place("Boroondara, Victoria, Australia", network_type='drive')
df_coords['osm_node'] = df_coords.apply(lambda row: ox.nearest_nodes(G, row['lon'], row['lat']), axis=1)

# Build the directed graph
G_scats = nx.DiGraph()
for _, row in df_coords.iterrows():
    G_scats.add_node(row['SCATS Number'], pos=(G.nodes[row['osm_node']]['x'], G.nodes[row['osm_node']]['y']))

EDGE_LIST = [
    (2820, 4321), (4321, 2820), (4321, 4032), (4032, 4321), (4032, 4057), (4057, 4032), (4032, 2825), (2825, 4032),
    (4262, 3001), (3001, 4262), (3001, 3662), (3662, 3001), (3662, 4335), (4335, 3662), (4321, 4335), (4335, 4321),
    (4270, 4272), (4272, 4270), (4272, 4040), (4040, 4272), (4040, 3804), (3804, 4040), (3804, 3682), (3682, 3804),
    (3682, 2000), (2000, 3682), (3662, 4324), (4324, 3662), (4324, 4034), (4034, 4324), (4034, 2200), (2200, 4034),
    (4262, 4263), (4263, 4262), (4263, 4266), (4266, 4263), (4266, 4821), (4821, 4266), (4262, 4821), (4821, 4262),
    (4262, 4812), (4812, 4262), (4263, 4812), (4812, 4263), (2820, 3662), (3662, 2820), (3662, 3002), (3002, 3662),
    (3002, 4263), (4263, 3002), (4321, 4051), (4051, 4321), (4051, 2827), (2827, 4051), (4051, 3180), (3180, 4051),
    (3180, 4057), (4057, 3180), (4057, 3127), (3127, 4057), (3127, 3122), (3122, 3127), (3122, 3120), (3120, 3122),
    (4034, 4032), (4032, 4034), (4034, 4035), (4035, 4034), (4035, 3120), (3120, 4035), (4032, 2825), (2825, 4032),
    (2820, 4335), (4335, 2820), (4335, 4324), (4324, 4335), (4324, 4264), (4264, 4324), (4264, 4270), (4270, 4264),
    (4263, 4264), (4264, 4263), (4812, 4270), (4270, 4812), (3120, 4040), (4040, 3120), (3122, 3804), (3804, 3122)
]

def flow_to_speed(flow):
    a, b, c = -1.4648375, 93.75, -flow
    disc = b**2 - 4*a*c
    if disc < 0:
        return 1
    sqrt_disc = math.sqrt(disc)
    s1 = (-b + sqrt_disc) / (2*a)
    s2 = (-b - sqrt_disc) / (2*a)
    return min(max(max(s1, s2), 1), 60)

def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

for (u, v) in EDGE_LIST:
    row_u = df_coords[df_coords['SCATS Number'] == u]
    row_v = df_coords[df_coords['SCATS Number'] == v]
    if row_u.empty or row_v.empty:
        continue
    lat1, lon1 = row_u.iloc[0]['lat'], row_u.iloc[0]['lon']
    lat2, lon2 = row_v.iloc[0]['lat'], row_v.iloc[0]['lon']
    distance = haversine(lat1, lon1, lat2, lon2)
    flow_row = df_pred[(df_pred['SCATS Number'] == v) & (df_pred['Timestamp'].astype(str) == chosen_timestamp)]
    flow = flow_row.iloc[0]['Predicted Flow'] if not flow_row.empty else 10
    speed = flow_to_speed(flow)
    travel_time = (distance / speed) * 3600 + 30
    G_scats.add_edge(u, v, weight=travel_time)

safe_filename = chosen_timestamp.replace(':', '-').replace(' ', '_')
export_path = f"scats_graph_exports/scats_graph_{safe_filename}.txt"
with open(export_path, 'w') as f:
    f.write("Nodes:\n")
    for node in G_scats.nodes():
        coord_row = df_coords[df_coords['SCATS Number'] == node]
        if not coord_row.empty:
            lat = coord_row.iloc[0]['lat']
            lon = coord_row.iloc[0]['lon']
            f.write(f"{int(node)}: ({lat},{lon})\n")
    f.write("\nEdges:\n")
    for u, v, data in G_scats.edges(data=True):
        f.write(f"({int(u)}, {int(v)}): {int(data['weight'])}\n")
    f.write("\nOrigin:\n")
    f.write(f"{origin_node}\n")
    f.write("\nDestinations:\n")
    f.write(f"{destination_node}\n")

try:
    paths = list(nx.shortest_simple_paths(G_scats, origin_node, destination_node, weight='weight'))
    for i, path in enumerate(paths[:3]):
        path_edges = list(zip(path[:-1], path[1:]))
        G_path = nx.DiGraph()
        total_time = 0
        for node in path:
            G_path.add_node(node, pos=G_scats.nodes[node]['pos'])
        for u, v in path_edges:
            weight = G_scats[u][v]['weight']
            G_path.add_edge(u, v, weight=weight)
            total_time += weight
        pos = nx.get_node_attributes(G_path, 'pos')
        offset_pos = {n: (x, y + 0.001) for n, (x, y) in pos.items()}
        plt.figure(figsize=(10, 8))
        nx.draw(G_path, pos, node_color='red', edge_color='green', node_size=150, arrows=True)
        nx.draw_networkx_labels(G_path, offset_pos, labels={n: str(n) for n in G_path.nodes()}, font_size=10, font_color='black')
        plt.title(f"Top-{i+1} Shortest Path ({chosen_timestamp})\nTotal Time: {int(total_time)} sec")
        plt.axis('off')
        plt.savefig(f"static/images/graph_{model_name}_{safe_filename}_path{i+1}.png", dpi=300, bbox_inches='tight')
        plt.close()
        print(f" Saved path {i+1} to static/images/graph_{safe_filename}_path{i+1}.png")
except nx.NetworkXNoPath:
    print(" No path found for the given origin and destination.")
