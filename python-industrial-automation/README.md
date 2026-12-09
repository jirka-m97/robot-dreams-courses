# Python for industrial automation

Homework from the robot_dreams course on Python for industrial automation and process
control, which ran from September to November 2025. The three tasks follow a typical
path of industrial data: reading raw data from a device, getting data from an online
service, and moving data into a database with a reproducible setup in Docker.

## 01_robot-trajectory-viewer

[01_robot-trajectory-viewer](01_robot-trajectory-viewer/) works with raw data from a
tracking system that follows a robotic arm. The data is a binary file of fixed-size
records. The script decodes the position of the arm from each record and draws its path
in 3D with Plotly. It can also run as a Dash web app that keeps reading the file and
redraws the trajectory as new records arrive. A sample stream is included.

## 02_weather-forecast

[02_weather-forecast](02_weather-forecast/) downloads a five-day hourly weather forecast
for Kladno from the Tomorrow.io API. It saves temperature, humidity, wind speed and
precipitation to a CSV file and draws them as four charts on a shared time axis. The API
key is kept in a `.env` file.

## 03_etl-pipeline-docker

[03_etl-pipeline-docker](03_etl-pipeline-docker/) is a small ETL pipeline split into two
Docker containers on a shared network. The first runs MongoDB. The second runs a Python
script that reads a dataset of concrete mixtures and their strength from CSV, cleans it,
adds timestamps and loads it into a MongoDB time-series collection in batches.
