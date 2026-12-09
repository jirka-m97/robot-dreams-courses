# Weather forecast viewer

This script downloads a weather forecast for Kladno from the
[Tomorrow.io](https://www.tomorrow.io/) API, stores it in a CSV file and draws it as
charts.

## What it does

1. Requests a forecast for the coordinates of Kladno for the next 120 hours with a
   one-hour step, in metric units.
2. Saves the result to `kladno_forecast.csv` with these columns: `datetime`,
   `temperature_C`, `humidity_%`, `wind_m_s` and `precipitation_mm_h`. If the file
   already exists, it is replaced with the new forecast.
3. Draws four charts under each other with a shared time axis: temperature, humidity,
   wind speed and precipitation. The figure is shown on screen and saved as
   `kladno_forecast.png` at 300 dpi.

The location, the length of the forecast and the time step can be changed at the top of
the script.

## Running

Install the libraries:

```
pip install requests python-dotenv pandas seaborn matplotlib
```

You need a free API key from Tomorrow.io. Put it into a `.env` file next to the script:

```
API_KEY = "your_api_key"
```

Then run:

```
python weather_forecast.py
```
