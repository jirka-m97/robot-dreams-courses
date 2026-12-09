# Python for industrial automation

Homework from the robot_dreams course *Python for industrial automation and
process control* (September–November 2025).

| # | Project | Tech | Description |
|---|---------|------|-------------|
| hw1 | [Robot arm 3D trajectory viewer](hw1/) | Python, Plotly, Dash | Reads a binary tracking stream of a robotic arm and shows its 3D trajectory as a quick Plotly preview or an interactive Dash web app. A sample stream is in `hw1/raw_tracking/`. |
| hw2 | [Weather forecast viewer](hw2/) | Python, Tomorrow.io API, pandas, Seaborn | Fetches a weather forecast for Kladno, saves it to CSV and plots temperature, humidity, wind speed and precipitation. |
| hw3 | [Industrial ETL pipeline](hw3/) | Python, Docker, MongoDB | Two Docker containers on a shared network: a Python ETL script loads a CSV dataset into MongoDB. Step-by-step guide (in Czech) in `hw3/README.md`. |

## Repository structure

```
rd_python_industry_auto/
├── hw1/   # robot-tracker.py + raw_tracking/ (sample binary data)
├── hw2/   # weather_forecast.py
└── hw3/   # Dockerfile, README.md, src/ (csv_etl.py, requirements.txt, Concrete_Data.csv)
```

## Running

- **hw1:** `pip install dash plotly`, set `FILE_TO_READ` in the script, then `python robot-tracker.py`
- **hw2:** `pip install requests python-dotenv pandas seaborn matplotlib`, put your Tomorrow.io API key into `.env` as `API_KEY`, then `python weather_forecast.py`
- **hw3:** see [hw3/README.md](hw3/README.md)
