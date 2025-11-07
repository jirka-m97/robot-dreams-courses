import pandas as pd
import os
from pymongo import MongoClient
from pymongo.errors import CollectionInvalid
from pymongo.database import Database, Collection
import logging
from datetime import datetime, timedelta
import time

# Logging setup 
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("etl_logger")

# MongoDB configuration 
MONGO_HOST = os.getenv("MONGO_HOST", "localhost")
MONGO_PORT = 27017
MONGO_DB = os.getenv("MONGO_DB", "concrete_db")
COLLECTION_NAME = "mixtures"


def connect_to_mongodb():
    """Connect to MongoDB and return both client and database."""
    try:
        client = MongoClient(f"mongodb://{MONGO_HOST}:{MONGO_PORT}/", serverSelectionTimeoutMS=5000)
        client.server_info()  
        db: Database = client[MONGO_DB]
        logger.info(f"MongoDB connection established ({MONGO_HOST}:{MONGO_PORT}, DB: {MONGO_DB})")
        return client, db
    except Exception as e:
        logger.error(f"Couldn’t connect to MongoDB → {e}")
        return None, None


def create_collection(db: Database, collection_name: str) -> Collection:
    """Create a time-series collection if needed."""
    options = {"timeField": "timestamp", "metaField": "metadata"}
    try:
        collection: Collection = db.create_collection(collection_name, timeseries=options)
        logger.info(f"New collection '{collection_name}' created as time-series.")
    except CollectionInvalid:
        logger.info(f"Collection '{collection_name}' already exists, reusing it.")
        collection = db[collection_name]
    return collection


def insert_data_in_batches(collection: Collection, data: pd.DataFrame, batch_size: int = 100, delay_seconds: float = 0.1):
    """Insert data into MongoDB in chunks with short pauses."""
    records = data.to_dict(orient="records")
    total = len(records)
    total_batches = (total + batch_size - 1) // batch_size

    logger.info(f"Preparing to upload {total} records → {total_batches} batches total.")

    for i in range(0, total, batch_size):
        batch_end = min(i + batch_size, total)
        batch = records[i:batch_end]
        batch_num = (i // batch_size) + 1
        try:
            result = collection.insert_many(batch)
            logger.info(f"[Batch {batch_num}/{total_batches}] Uploaded {len(result.inserted_ids)} records ({i+1}-{batch_end}).")
            if batch_end < total:
                logger.debug(f"Pausing {delay_seconds:.1f}s before next batch...")
                time.sleep(delay_seconds)
        except Exception as e:
            logger.error(f"Problem while inserting batch {batch_num}: {e}")
            raise


def main():
    # --- Step 1: Read CSV file ---
    path = "Concrete_Data.csv"
    logger.info(f"Loading dataset from '{path}'...")

    try:
        csv_df = pd.read_csv(path)
        logger.info("Data successfully loaded into memory.")
    except Exception as e:
        logger.error(f"Failed to open the CSV file: {e}")
        return

    # --- Step 2: Clean and prepare the data ---
    csv_df.columns = [
        "cement",
        "slag",
        "fly_ash",
        "water",
        "superplasticizer",
        "coarse_agg",
        "fine_agg",
        "age_days",
        "strength_mpa",
    ]

    # Make sure everything is numeric
    for col in csv_df.columns:
        csv_df[col] = pd.to_numeric(csv_df[col], errors="coerce")

  # Add timestamps and metadata
    start_time = datetime.now()
    csv_df["timestamp"] = [start_time + timedelta(seconds=i) for i in range(len(csv_df))]
    csv_df["metadata"] = [{"source": os.path.basename(path)} for _ in range(len(csv_df))]

    logger.info("Dataset cleaned and ready. Here’s a quick preview:")
    print(csv_df.head())

    # --- Step 3: Send data to MongoDB ---
    client, db = connect_to_mongodb()
    if not client:
        return

    collection = create_collection(db, COLLECTION_NAME)

    try:
        insert_data_in_batches(collection, csv_df, batch_size=200, delay_seconds=0.1)
        logger.info("Data upload completed without errors.")
    except Exception as e:
        logger.error(f"Upload failed: {e}")
    finally:
        client.close()
        logger.info("MongoDB connection closed.")


if __name__ == "__main__":
    main()