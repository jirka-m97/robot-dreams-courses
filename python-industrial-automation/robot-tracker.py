# ================================================================
# Robot Arm – 3D Trajectory Viewer
#
# This script shows the 3D trajectory of a robotic arm
# from a binary data file with tracking records.
#
# Modes:
#   1) Native Plotly viewer  → quick preview (opens in browser window)
#   2) Dash web app          → interactive app (opens at http://127.0.0.1:8050)
#
# Usage:
#   - Set the path to your binary file in FILE_TO_READ.
#   - Install: pip install dash plotly
#   - At the bottom of this file, switch True/False to choose mode.
# ================================================================

import os
import io
import struct
from collections import deque

import dash
from dash import dcc, html
from dash.dependencies import Output, Input, State
import plotly.graph_objects as go

# --- CONFIG ---
FILE_TO_READ = r"raw_tracking\raw-teststream-20250925-151535"
STRUCT_FMT = "<iQHHffffffff"      # 48 bytes per record
RECORD_SIZE = struct.calcsize(STRUCT_FMT)
MAX_LEN = 6000
INTERVAL_MS = 100

xq, yq, zq = deque(maxlen=MAX_LEN), deque(maxlen=MAX_LEN), deque(maxlen=MAX_LEN)

def unpack_record(raw: bytes):
    (_frame_id, _ts, _rb_index, _flags, _mean_error,
     px, py, pz, _ox, _oy, _oz, _ow) = struct.unpack(STRUCT_FMT, raw)
    return {"x": px, "y": py, "z": pz}

def make_3d_figure():
    fig = go.Figure()
    fig.add_scatter3d(
        x=list(xq), y=list(yq), z=list(zq),
        mode="lines+markers",
        marker=dict(size=3), line=dict(width=2),
    )
    fig.update_layout(
        scene=dict(
            xaxis_title="X", yaxis_title="Y", zaxis_title="Z",
            aspectmode="cube",
        ),
        width=1100, height=700,
        margin=dict(l=0, r=0, t=20, b=160),
    )
    return fig

# --- Dash app ---
app = dash.Dash(__name__)
app.title = "Robot Tracker"

app.layout = html.Div(
    [
        html.H1(
            "Robot Arm – 3D Trajectory",
            style={"textAlign": "center", "fontSize": "32px", "margin": "6px 0 6px"}
        ),
        html.Div(
            dcc.Graph(id="traj-3d", figure=make_3d_figure(),
                      style={"height": "70vh", "width": "70%"}),
            style={"display": "flex", "justifyContent": "center",
                   "alignItems": "flex-start", "marginTop": "0px"},
        ),
        html.Div(id="file-info", style={"marginTop": "6px", "fontFamily": "Arial, sans-serif"}),
        dcc.Store(id="file-offset", data=380 * RECORD_SIZE),
        dcc.Interval(id="interval", interval=INTERVAL_MS, n_intervals=0),
    ],
    style={"padding": "8px", "fontFamily": "Arial, sans-serif"},
)

@app.callback(
    [Output("traj-3d", "figure"), Output("file-offset", "data")],
    [Input("interval", "n_intervals")], [State("file-offset", "data")],
    prevent_initial_call=False,
)
def update_graph(_n, file_offset):
    new_offset = file_offset or 0
    if os.path.exists(FILE_TO_READ):
        with open(FILE_TO_READ, "rb") as f:
            f.seek(new_offset, io.SEEK_SET)
            data = f.read(RECORD_SIZE)
            if len(data) == RECORD_SIZE:
                rec = unpack_record(data)
                xq.append(rec["x"]); yq.append(rec["y"]); zq.append(rec["z"])
                new_offset += RECORD_SIZE
    return make_3d_figure(), new_offset

# --- Native Plotly viewer ---
if __name__ == "__main__" and True:  # True = native, False = skip
    xs, ys, zs = [], [], []
    if os.path.exists(FILE_TO_READ):
        with open(FILE_TO_READ, "rb") as f:
            while True:
                data = f.read(RECORD_SIZE)
                if len(data) < RECORD_SIZE: break
                rec = unpack_record(data)
                xs.append(rec["x"]); ys.append(rec["y"]); zs.append(rec["z"])

    fig = go.Figure([go.Scatter3d(
        x=xs, y=ys, z=zs, mode="lines+markers",
        marker=dict(size=3), line=dict(width=2)
    )])
    fig.update_layout(
        title=dict(text="Robot Arm – 3D Trajectory", x=0.5, y=0.95,
                   xanchor="center", yanchor="top",
                   font=dict(family="Arial, sans-serif", size=32, color="black")),
        scene=dict(xaxis_title="X", yaxis_title="Y", zaxis_title="Z", aspectmode="cube"),
        width=1100, height=700, margin=dict(l=10, r=10, t=80, b=20),
    )
    fig.show()

# --- Dash web app ---
if __name__ == "__main__" and False:  # True = dash, False = skip
    if not os.path.exists(FILE_TO_READ):
        print(f"Warning: {FILE_TO_READ} does not exist – UI will run, data will be read once the file is available.")
    app.run(debug=True)
