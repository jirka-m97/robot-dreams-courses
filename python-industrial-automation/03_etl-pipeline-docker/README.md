# Industrial ETL pipeline with Docker and MongoDB

An exercise from the robot_dreams course. The task was to build a small ETL pipeline
from two Docker containers that talk to each other over a shared network. The original
instructions in Czech are in [README_cs.md](README_cs.md).

## What the pipeline does

The Python script `src/csv_etl.py` runs these steps:

1. **Extract**: reads `Concrete_Data.csv`, a dataset of 1030 concrete mixtures. Each row
   lists the amounts of cement, slag, fly ash, water, superplasticizer and coarse and
   fine aggregate, the age of the concrete in days and its compressive strength in MPa.
2. **Transform**: renames the columns to short names (`cement`, `slag`, `fly_ash`, ...,
   `strength_mpa`), converts all values to numbers and adds a timestamp and metadata
   with the source file to every row.
3. **Load**: connects to MongoDB, creates the `mixtures` time-series collection in the
   `concrete_db` database if it does not exist yet, and uploads the data in batches of
   200 rows. Every step is logged.

The database host and name come from the environment variables `MONGO_HOST` and
`MONGO_DB` set in the `Dockerfile`. MongoDB is expected on the standard port 27017.

## Network

Create a network so the two containers can reach each other:

```
docker network create mongo-etl-net
```

## MongoDB

```
docker run -v ./data:/app/data --network="mongo-etl-net" -d -p 27017:27017 --name "mongo-etl-db" mongo:latest
```

This starts the `mongo-etl-db` container from the `mongo:latest` image in the background,
connects it to `mongo-etl-net` and opens port 27017.

## Building the ETL image

Run this in the folder with the `Dockerfile`:

```
docker build -t csv_etl_loader .
```

The `Dockerfile` decides which Python version is used, which libraries get installed and
which script runs. Because both containers are on the same network, it is enough to set
`ENV MONGO_HOST=mongo-etl-db` in the `Dockerfile`. Docker finds the database by the
container name, so no IP address is needed. The script and `requirements.txt` are in
`src/`, next to the `Dockerfile`, so they are easy to copy into the image. After the
build, `docker images` shows a new `csv_etl_loader` image.

## Running the ETL

```
docker run --rm --name "elt_script" --network="mongo-etl-net" -v ./data:/app/data csv_etl_loader
```

## Checking the data

A MongoDB GUI such as Studio 3T is handy for looking at the collection, checking that the
data loaded correctly and running queries.
