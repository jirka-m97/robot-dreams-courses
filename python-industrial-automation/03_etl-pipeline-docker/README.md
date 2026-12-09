# Industrial ETL pipeline with Docker and MongoDB

An exercise from the robot_dreams course. Two Docker containers talk to each other over
a shared network. One runs a Python ETL script (`src/csv_etl.py`) that reads
`Concrete_Data.csv`, adds timestamps and metadata and uploads the data in batches. The
other runs MongoDB, which stores the data in a time-series collection.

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
