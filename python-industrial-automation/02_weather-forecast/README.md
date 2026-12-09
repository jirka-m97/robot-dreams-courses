# 02 – Weather forecast viewer

Fetches a weather forecast for Kladno (Czech Republic) from the
[Tomorrow.io](https://www.tomorrow.io/) API, saves it to `kladno_forecast.csv` and
plots temperature, humidity, wind speed and precipitation in four subplots with a
shared time axis. The chart is also saved as a 300 dpi PNG (`kladno_forecast.png`).

Location, forecast length (default 120 hours) and time step (default 1 hour) are
set at the top of the script.

## Run

1. Install the dependencies:
   ```bash
   pip install requests python-dotenv pandas seaborn matplotlib
   ```
2. Create a `.env` file next to the script:
   ```
   API_KEY = "your_api_key"
   ```
3. Run:
   ```bash
   python weather_forecast.py
   ```
