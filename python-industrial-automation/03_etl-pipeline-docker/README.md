# 03 – Industrial ETL pipeline (Docker + MongoDB)

Practical exercise from the robot_dreams course: two Docker containers that
communicate over a shared Docker network.

1. **Python ETL script** (`src/csv_etl.py`) – reads the source CSV
   (`Concrete_Data.csv`), adds timestamps and metadata and loads the data in batches.
2. **MongoDB container** – a running database server that stores the data from the
   CSV in a time-series collection.

---

## 1. Create a Docker network

The network lets the two containers talk to each other:

```bash
docker network create mongo-etl-net
```

## 2. Start the MongoDB database

```bash
docker run -v ./data:/app/data --network="mongo-etl-net" -d -p 27017:27017 --name "mongo-etl-db" mongo:latest
```

- starts the **mongo-etl-db** container from the `mongo:latest` image
- runs in the background (`-d`)
- is connected to the **mongo-etl-net** network
- exposes port **27017** (MongoDB)

## 3. Build the image with the Python script

Run in the folder that contains the `Dockerfile`:

```bash
docker build -t csv_etl_loader .
```

- the build follows the instructions in the `Dockerfile` (Python version, libraries
  to install, script to run)
- because both containers share one Docker network, the `Dockerfile` only sets
  `ENV MONGO_HOST=mongo-etl-db` – no IP address is needed, Docker resolves the
  container by its name
- the `Dockerfile` sits next to the `src` folder, so the source files are easy to
  copy into the image
- all source code and dependencies (`csv_etl.py`, `requirements.txt`) are in `src/`
- after a successful build, `docker images` lists a new image **csv_etl_loader**

## 4. Run the ETL container

```bash
docker run --rm --name "elt_script" --network="mongo-etl-net" -v ./data:/app/data csv_etl_loader
```

## 5. Check the loaded data

- use a MongoDB GUI such as Studio 3T
- check that the data is correct
- run queries over the collection
