# Robot arm 3D trajectory viewer

This script visualises the movement of a robotic arm recorded by a motion tracking
system. The tracking system writes a binary file, and the script turns it into a 3D
picture of the path the arm took.

## Input data

The input is a binary stream of records, each 48 bytes long. A record is read with the
`struct` format `<iQHHffffffff` and contains:

- frame id
- timestamp
- index of the tracked rigid body
- flags
- mean tracking error
- position x, y and z
- orientation as a quaternion

The script uses only the position. A sample recording is in `raw_tracking/`.

## Two ways to view it

At the bottom of `robot-tracker.py` there are two blocks that you switch on and off with
`True` and `False`.

- **Plotly preview** (on by default) reads the whole file and opens a 3D chart of the
  trajectory in the browser. It is good for a quick look at a finished recording.
- **Dash app** starts a small web app at http://127.0.0.1:8050. Every 100 ms it reads
  the records added to the file since the last read and redraws the trajectory, so you
  can watch a recording while it is still being written. It keeps up to 6000 most
  recent points.

## Running

```
pip install dash plotly
python robot-tracker.py
```

The file to read is set in `FILE_TO_READ` at the top of the script. By default it points
to the sample in `raw_tracking/`.
