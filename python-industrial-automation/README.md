# Python for industrial automation

Homework from the robot_dreams course *Python for industrial automation and
process control* (September–November 2025).

| # | Project | Tech | Description |
|---|---------|------|-------------|
| 01 | [Robot arm 3D trajectory viewer](01_robot-trajectory-viewer/) | Python, Plotly, Dash | Reads a binary tracking stream of a robotic arm and shows its 3D trajectory, either as a quick Plotly preview or as a live-updating Dash web app. |
| 02 | [Weather forecast viewer](02_weather-forecast/) | Python, Tomorrow.io API, pandas, Seaborn | Fetches a 5-day hourly forecast for Kladno, saves it to CSV and plots temperature, humidity, wind speed and precipitation. |
| 03 | [Industrial ETL pipeline](03_etl-pipeline-docker/) | Python, Docker, MongoDB | Two Docker containers on a shared network: a Python ETL script loads a CSV dataset into a MongoDB time-series collection. |

```
python-industrial-automation/
├── 01_robot-trajectory-viewer/   # robot-tracker.py + raw_tracking/ (sample binary stream)
├── 02_weather-forecast/          # weather_forecast.py
└── 03_etl-pipeline-docker/       # Dockerfile, src/ (csv_etl.py, requirements.txt, Concrete_Data.csv)
```
