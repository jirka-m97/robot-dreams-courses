# Robot arm 3D trajectory viewer

Shows the 3D trajectory of a robotic arm recorded by a tracking system.

The input file is a binary stream of 48-byte records (`<iQHHffffffff`). Each record holds
the frame id, timestamp, rigid body index, flags, mean error, x/y/z position and an
orientation quaternion. The script only uses the position.

At the bottom of the script you can switch between two modes with `True`/`False`. The
first opens a static Plotly chart in the browser. The second starts a Dash app at
http://127.0.0.1:8050 that keeps reading the file and redraws the trajectory every 100 ms.

```
pip install dash plotly
python robot-tracker.py
```

The data file is set in `FILE_TO_READ`. By default it points to the sample in
`raw_tracking/`.
