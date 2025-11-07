# Use Python 3.12 as the base image 
FROM python:3.12

# Set the working folder inside the container
WORKDIR /app

# Copy all source files into the container
COPY src /app

# Install everything the app needs 
RUN pip install --no-cache-dir -r requirements.txt

# Default MongoDB connection details 
ENV MONGO_HOST=mongo-etl-db
ENV MONGO_PORT=27017
ENV MONGO_DB=concrete_db

# Run the ETL script once the container starts
CMD ["python", "csv_etl.py"]