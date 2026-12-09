# Weather forecast viewer

Downloads a weather forecast for Kladno from the Tomorrow.io API and saves it to
`kladno_forecast.csv`. It then plots temperature, humidity, wind speed and precipitation
under each other on a shared time axis and saves the chart as `kladno_forecast.png`.
The location, the forecast length (120 hours) and the time step (1 hour) are set at the
top of the script.

Install the libraries:

```
pip install requests python-dotenv pandas seaborn matplotlib
```

Create a `.env` file next to the script with your key:

```
API_KEY = "your_api_key"
```

Then run `python weather_forecast.py`.
