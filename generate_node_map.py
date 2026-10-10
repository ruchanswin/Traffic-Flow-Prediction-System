import pandas as pd
import osmnx as ox
import networkx as nx
import matplotlib.pyplot as plt
from adjustText import adjust_text
import os

# Ensure output directory
os.makedirs("static/images", exist_ok=True)

# Load coordinates and metadata
df_coords = pd.read_csv("data/Data_2006/scats_data/scats_average_coords.csv").dropna(subset=['lat', 'lon'])
site_metadata = pd.read_csv("data/Data_2006/scats_data/SCATSSiteListingSpreadsheet_VicRoads.csv")
site_map = dict(zip(site_metadata["Site Number"], site_metadata["Location Description"]))

# Edge list (only nodes in here will be plotted)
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

# Snap to OSM
G_osm = ox.graph_from_place("Boroondara, Victoria, Australia", network_type='drive')
df_coords['osm_node'] = df_coords.apply(lambda row: ox.nearest_nodes(G_osm, row['lon'], row['lat']), axis=1)

# Build filtered node set
connected_nodes = set(u for u, v in EDGE_LIST) | set(v for u, v in EDGE_LIST)
df_coords = df_coords[df_coords['SCATS Number'].isin(connected_nodes)]

# Create graph
G = nx.DiGraph()
for _, row in df_coords.iterrows():
    G.add_node(row['SCATS Number'], pos=(G_osm.nodes[row['osm_node']]['x'], G_osm.nodes[row['osm_node']]['y']))

for u, v in EDGE_LIST:
    if u in G.nodes() and v in G.nodes():
        G.add_edge(u, v)

# Draw
# Draw the graph with reduced whitespace
plt.figure(figsize=(15, 13))
pos = nx.get_node_attributes(G, 'pos')
nx.draw_networkx(G, pos, node_color='black', edge_color='gray', node_size=100, arrows=True)

# Labels with adjusted positions
texts = []
for node, (x, y) in pos.items():
    label = site_map.get(node, str(node))
    texts.append(plt.text(x, y, label, fontsize=12, color='black'))

# Minimize label overlaps
adjust_text(texts, only_move={'points': 'y', 'texts': 'y'}, arrowprops=dict(arrowstyle="-", color='gray', lw=0.5))

# Clean layout
plt.title("SCATS Node Network with Paths", pad=10)
plt.axis('off')

# Key additions to reduce whitespace
plt.tight_layout(pad=0.5)
plt.subplots_adjust(left=0.01, right=0.99, top=0.95, bottom=0.01)

# Save the final image
plt.savefig("static/images/scats_network_map.png", dpi=300, bbox_inches='tight')
plt.close()
