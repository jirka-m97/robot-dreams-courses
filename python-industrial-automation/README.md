# Python for industrial automation

Homework from the robot_dreams course on Python for industrial automation and process
control (September to November 2025).

- [01_robot-trajectory-viewer](01_robot-trajectory-viewer/): reads a binary tracking
  stream from a robotic arm and draws its 3D trajectory, either as a quick Plotly preview
  or as a Dash app that keeps updating.
- [02_weather-forecast](02_weather-forecast/): downloads a 5-day hourly forecast for
  Kladno, saves it to CSV and plots temperature, humidity, wind and precipitation.
- [03_etl-pipeline-docker](03_etl-pipeline-docker/): two Docker containers on one network,
  a Python ETL script and MongoDB. The script loads a CSV dataset into a time-series
  collection.
