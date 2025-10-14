# ==============================================================
# Weather Data Viewer – Tomorrow.io Forecast Fetch & CSV Visualization
# --------------------------------------------------------------
# Author: Jiří Mach
# Description:
#   This script fetches weather forecast data from the Tomorrow.io API
#   for Kladno (Czech Republic), saves it to a CSV file, and visualizes
#   key meteorological parameters (temperature, humidity, wind speed,
#   and precipitation) using Seaborn and Matplotlib.
#
# Features:
#   - Secure API key management via environment variables (.env)
#   - Fetch forecast data with configurable coordinates, period, and timestep
#   - Automatic saving to CSV
#   - Visualize multiple parameters in separate subplots with shared X-axis
#
# Requirements:
#   Python 3.8+
#   pip install requests python-dotenv pandas seaborn matplotlib
#
# Usage:
#   1. Create a ".env" file in the same directory containing:
#        API_KEY = "your_api_key"
#   2. Run the script:
#        python weather_forecast.py
# ==============================================================

import requests
import json
import os
import csv
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import FormatStrFormatter
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from pprint import pprint

# -------------------------------
# Configuration
# -------------------------------
load_dotenv()
API_KEY = os.getenv("API_KEY")
if not API_KEY:
    raise ValueError("API_KEY not found. Define it in your .env file (API_KEY = 'your_key').")

LAT = 50.1475         # Kladno latitude
LON = 14.1028         # Kladno longitude
CSV_FILE = "kladno_forecast.csv"
FORECAST_HOURS = 120  # Forecast period in hours
TIMESTEP = "1h"       # "1m" = per minute, "1h" = per hour

# -------------------------------
# Fetch forecast data
# -------------------------------
def get_forecast(lat: float, lon: float, hours_ahead: int = FORECAST_HOURS, timestep: str = TIMESTEP):
    end_time = datetime.utcnow() + timedelta(hours=hours_ahead)
    url = "https://api.tomorrow.io/v4/timelines"
    params = {
        "apikey": API_KEY,
        "location": f"{lat},{lon}",
        "fields": [
            "temperature",
            "humidity",
            "windSpeed",
            "precipitationIntensity"
        ],
        "units": "metric",
        "startTime": datetime.utcnow().isoformat() + "Z",
        "endTime": end_time.isoformat() + "Z",
        "timesteps": [timestep]
    }
    headers = {"accept": "application/json"}

    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
        return None
    except json.JSONDecodeError as e:
        print(f"JSON parsing error: {e}")
        return None

# -------------------------------
# Save data to CSV
# -------------------------------
def save_to_csv(data: dict, filename: str):
    """Save forecast data to a CSV file. If an existing file is found, 
    it is deleted first to refresh the data with the latest forecast."""

    if os.path.exists(filename):
        os.remove(filename)
        print(f"Existing file '{filename}' removed.")

    try:
        intervals = data["data"]["timelines"][0]["intervals"]
    except (KeyError, IndexError):
        print("Unexpected API response structure.")
        pprint(data)
        return

    with open(filename, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow([
            "datetime",
            "temperature_C",
            "humidity_%", 
            "wind_m_s",
            "precipitation_mm_h"
        ])
        for interval in intervals:
            values = interval["values"]
            writer.writerow([
                interval["startTime"],
                values.get("temperature"),
                values.get("humidity"),
                values.get("windSpeed"),
                values.get("precipitationIntensity")
            ])
    print(f"Data successfully saved to {filename}")

# -------------------------------
# Plot data using Seaborn
# -------------------------------
def plot_data(csv_file: str):
    # Load data
    df = pd.read_csv(csv_file)
    df["datetime"] = pd.to_datetime(df["datetime"])
    df["precipitation_mm_h"] = df["precipitation_mm_h"].round(2)

    # Setup figure
    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(4, 1, figsize=(12, 10), sharex=True, gridspec_kw={'hspace':0.05})
    fig.suptitle("Kladno Weather Forecast", fontsize=16, y=0.95, fontweight='bold')
    fig.text(0.5, 0.91, f"Latitude: {LAT}, Longitude: {LON}", ha='center', fontsize=12, fontstyle='italic')

    # Temperature
    sns.lineplot(ax=axes[0], x="datetime", y="temperature_C", data=df, color="red")
    axes[0].set_ylabel("Temperature (°C)", labelpad=10, fontsize=12,color="red", fontweight='bold')
    axes[0].yaxis.set_major_formatter(FormatStrFormatter('%.1f'))
    axes[0].set_xlabel("")
    axes[0].tick_params(labelbottom=False, pad=5)

    # Humidity
    sns.lineplot(ax=axes[1], x="datetime", y="humidity_%", data=df, color="blue")
    axes[1].set_ylabel("Humidity (%)", labelpad=4, fontsize=12, color="blue", fontweight='bold')
    axes[1].yaxis.set_major_formatter(FormatStrFormatter('%.1f'))
    axes[1].set_xlabel("")
    axes[1].tick_params(labelbottom=False, pad=5)

    # Wind Speed
    sns.lineplot(ax=axes[2], x="datetime", y="wind_m_s", data=df, color="green")
    axes[2].set_ylabel("Wind Speed (m/s)", labelpad=15, fontsize=12, color="green",fontweight='bold')
    axes[2].yaxis.set_major_formatter(FormatStrFormatter('%.1f'))
    axes[2].set_xlabel("")
    axes[2].tick_params(labelbottom=False, pad=5)

    # Precipitation
    sns.lineplot(ax=axes[3], x="datetime", y="precipitation_mm_h", data=df, color="purple")
    axes[3].set_ylabel("Precipitation (mm/h)", labelpad=9, fontsize=12, color="purple", fontweight='bold')
    axes[3].yaxis.set_major_formatter(FormatStrFormatter('%.2f'))
    axes[3].set_xlabel("Time (HH:MM)", labelpad=10, fontsize=12, fontweight='bold')
    axes[3].tick_params(labelbottom=True, pad=5)

    # X-axis formatting (hours only)
    hours_fmt = mdates.DateFormatter('%H:%M')
    axes[3].xaxis.set_major_formatter(hours_fmt)

    # Date annotations below X-axis
    first_date = df["datetime"].dt.date.iloc[0]
    last_date = df["datetime"].dt.date.iloc[-1]
    axes[3].text(0.1, -0.28, f"|← {first_date}",
                 ha='center', va='top', fontsize=11, color='black', fontweight='bold',
                 transform=axes[3].transAxes)
    axes[3].text(0.90, -0.28, f"{last_date} →|",
                 ha='center', va='top', fontsize=11, color='black', fontweight='bold',
                 transform=axes[3].transAxes)

    plt.tight_layout(rect=[0, 0, 1, 0.96])
    
    # Save figure with same name as CSV
    output_file = os.path.splitext(csv_file)[0] + ".png"
    fig.savefig(output_file, dpi=300, bbox_inches="tight")
    print(f"Graph saved as {output_file}")

    plt.show()

# -------------------------------
# Main
# -------------------------------
def main():
    forecast_data = get_forecast(LAT, LON, FORECAST_HOURS, TIMESTEP)
    if forecast_data:
        save_to_csv(forecast_data, CSV_FILE)
        plot_data(CSV_FILE)
    else:
        print("Failed to retrieve forecast data.")

if __name__ == "__main__":
    main()
