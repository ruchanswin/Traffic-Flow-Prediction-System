from flask import Flask, request, render_template_string
import subprocess
import os
import pandas as pd

app = Flask(__name__)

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

# Load SCATS site mapping
metadata = pd.read_csv("data/Data_2006/scats_data/SCATSSiteListingSpreadsheet_VicRoads.csv")
node_name_map = dict(zip(metadata["Location Description"], metadata["Site Number"]))
reverse_name_map = {v: k for k, v in node_name_map.items()}
allowed_ids = set(u for u, v in EDGE_LIST) | set(v for u, v in EDGE_LIST)
dropdown_nodes = sorted((name, num) for name, num in node_name_map.items() if num in allowed_ids)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>SCATS Traffic Route Search</title>
    <style>
    * {
        box-sizing: border-box;
    }
    body {
        margin: 0;
        font-family: 'Segoe UI', sans-serif;
        background-color: #f4f6f8;
        color: #2c3e50;
    }
    .main-container {
        display: flex;
        flex-direction: row;
        height: 100vh;
        overflow: hidden;
    }
    .map-section {
        flex: 1.5;  /*  Wider map panel */
        padding: 0;
        overflow: auto;
        background-color: #ffffff;
    }
    .map-img {
        width: 100%;
        height: 100%;
        object-fit: contain;
        display: block;
        margin: 0 auto;
        padding: 0.5em;
        background-color: #fff;
        border: none;
        box-shadow: none;  /*  Remove clutter */
    }
    .form-section {
        flex: 1;
        padding: 2em;
        overflow-y: auto;
        background: #ffffff;
        box-shadow: -2px 0 5px rgba(0, 0, 0, 0.05);
    }
    h1 {
        text-align: center;
        margin-bottom: 1em;
        color: #2980b9;
    }
    label {
        font-weight: 600;
        margin-top: 1em;
        display: block;
    }
    input, select, button {
        width: 100%;
        padding: 10px;
        margin-top: 0.3em;
        border: 1px solid #ccc;
        border-radius: 5px;
    }
    button {
        background-color: #2980b9;
        color: white;
        font-weight: bold;
        margin-top: 1.5em;
        transition: 0.2s ease;
    }
    button:hover {
        background-color: #3498db;
    }
    pre {
        background: #f7f9fa;
        padding: 1em;
        white-space: pre-wrap;
        border-radius: 6px;
        margin-top: 2em;
        font-size: 0.9em;
        border: 1px solid #ddd;
    }
    .result-title {
        margin-top: 2em;
        font-size: 1.2em;
        font-weight: bold;
        color: #2d3436;
    }
    .route-img {
        margin-top: 1em;
        max-width: 100%;
        border-radius: 6px;
        border: 1px solid #ddd;
    }
    @media screen and (max-width: 1000px) {
        .main-container {
            flex-direction: column;
        }
        .map-section {
            max-height: 50vh;
        }
    }
</style>

</head>
<body>
    <div class="main-container">
        <!-- Map Section -->
        <div class="map-section">
            <img src="{{ url_for('static', filename='images/scats_network_map.png') }}" alt="SCATS Network Map" class="map-img">
        </div>

        <!-- Form and Results Section -->
        <div class="form-section">
            <h1>🚦 SCATS Route Planner</h1>
            <form method="POST">
                <label>DateTime (yyyy-mm-dd hh:mm:ss):</label>
                <input name="datetime" placeholder="2006-10-21 14:00:00" required value="{{ datetime }}">

                <label>Origin Node:</label>
                <select name="origin">
                    {% for name, num in dropdown_nodes %}
                    <option value="{{ num }}" {% if origin == num|string %}selected{% endif %}>{{ name }}</option>
                    {% endfor %}
                </select>

                <label>Destination Node:</label>
                <select name="destination">
                    {% for name, num in dropdown_nodes %}
                    <option value="{{ num }}" {% if destination == num|string %}selected{% endif %}>{{ name }}</option>
                    {% endfor %}
                </select>

                <label>Algorithm:</label>
                <select name="algorithm">
                    <option value="BFS">BFS</option>
                    <option value="DFS">DFS</option>
                    <option value="Astar">A*</option>
                    <option value="GBFS">GBFS</option>
                    <option value="CUS1">Dijkstra (CUS1)</option>
                    <option value="CUS2">RBFS (CUS2)</option>
                </select>

                <label>Prediction Model:</label>
                <select name="model">
                    <option value="xgboost">XGBoost</option>
                    <option value="lstm">LSTM</option>
                    <option value="gru">GRU</option>
                </select>

                <button type="submit">Run Search</button>
            </form>

            {% if output %}
            <div class="result-title">🔍 Route Search Result</div>
            <pre>
<strong>Origin:</strong> {{ reverse_name_map.get(origin|int, origin) }}
<strong>Destination:</strong> {{ reverse_name_map.get(destination|int, destination) }}
{% set lines = output.splitlines() %}
{% if lines|length >= 2 %}
<strong>Reached Node:</strong> {{ reverse_name_map.get(lines[0].split()[0]|int, lines[0].split()[0]) }}
<strong>Path Length:</strong> {{ lines[0].split()[1] }} nodes
<strong>Path:</strong>
{% for n in lines[1].split() %}
  {{ reverse_name_map.get(n|int, n) }}{% if not loop.last %} → {% endif %}
{% endfor %}
{% endif %}
{% for line in lines[2:] %}
{{ line }}
{% endfor %}
            </pre>

            {% for i in range(1, 4) %}
            <img src="{{ url_for('static', filename='images/graph_' ~ model ~ '_' ~ datetime.replace(':', '-').replace(' ', '_') ~ '_path' ~ i ~ '.png') }}" class="route-img" alt="Path {{ i }} Graph">
            {% endfor %}
            {% endif %}
        </div>
    </div>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    output = None
    origin = destination = datetime = model = ""

    if request.method == "POST":
        datetime = request.form["datetime"]
        algorithm = request.form["algorithm"]
        origin = request.form["origin"]
        destination = request.form["destination"]
        model = request.form["model"]

        safe_filename = datetime.replace(":", "-").replace(" ", "_")
        graph_file = f"scats_graph_exports/scats_graph_{safe_filename}.txt"

        subprocess.run(["python", "edges.py", origin, destination, model], input=f"{datetime}\n", text=True)

        if not os.path.exists(graph_file):
            output = "Graph file could not be generated. Check your input."
        else:
            try:
                result = subprocess.run(
                    ["python", "main.py", graph_file, algorithm],
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                output = result.stdout or result.stderr
            except Exception as e:
                output = str(e)

    return render_template_string(
        HTML_TEMPLATE,
        output=output,
        origin=origin,
        destination=destination,
        datetime=datetime,
        model=model,
        dropdown_nodes=dropdown_nodes,
        reverse_name_map=reverse_name_map
    )

if __name__ == "__main__":
    app.run(debug=True, port=8000)
