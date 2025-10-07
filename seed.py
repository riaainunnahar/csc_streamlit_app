import os
import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import logging
from tqdm import tqdm

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)

load_dotenv()

# --- Configuration ---
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "password")
DB_NAME = os.getenv("DB_NAME", "electric_vehicles")
DB_PORT = os.getenv("DB_PORT", 3307)
CHUNK_SIZE = 10000
MAX_ROWS = None  # Set to None to seed all rows


# --- Database Connection ---
try:
    engine = create_engine(
        f"mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )
    logging.info("Successfully connected to the database.")
except Exception as e:
    logging.error(f"Error connecting to the database: {e}")
    exit(1)


# --- Table Creation ---
def create_table():
    try:
        logging.info("Creating table 'vehicles' if it doesn't exist...")
        create_table_query = """
        CREATE TABLE IF NOT EXISTS vehicles (
            `VIN (1-10)` VARCHAR(10),
            County VARCHAR(255),
            City VARCHAR(255),
            State VARCHAR(255),
            `Postal Code` VARCHAR(20),
            `Model Year` INT,
            Make VARCHAR(255),
            Model VARCHAR(255),
            `Electric Vehicle Type` VARCHAR(255),
            `Clean Alternative Fuel Vehicle (CAFV) Eligibility` VARCHAR(255),
            `Electric Range` INT,
            `Base MSRP` INT,
            `Legislative District` INT,
            `DOL Vehicle ID` VARCHAR(255),
            `Vehicle Location` VARCHAR(255),
            `Electric Utility` VARCHAR(255),
            `2020 Census Tract` BIGINT
        );
        """
        with engine.connect() as connection:
            connection.execute(text(create_table_query))
        logging.info("Table 'vehicles' created or already exists.")
    except Exception as e:
        logging.error(f"Error creating table: {e}")
        exit(1)


# --- Data Seeding ---
def seed_data():
    try:
        logging.info("Starting data seeding...")
        total_rows_seeded = 0
        with tqdm(total=MAX_ROWS, desc="Seeding data") as pbar:
            for chunk in pd.read_csv(
                "data/electric_vehicle_population_data.csv", chunksize=CHUNK_SIZE
            ):
                if MAX_ROWS is not None and total_rows_seeded >= MAX_ROWS:
                    break

                rows_to_seed = len(chunk)
                if MAX_ROWS is not None:
                    rows_to_seed = min(len(chunk), MAX_ROWS - total_rows_seeded)
                    chunk = chunk.head(rows_to_seed)

                chunk = chunk.where(pd.notnull(chunk), None)

                try:
                    chunk.to_sql(
                        "vehicles", con=engine, if_exists="append", index=False
                    )
                    total_rows_seeded += rows_to_seed
                    pbar.update(rows_to_seed)
                except Exception as e:
                    logging.error(f"Error inserting chunk into the database: {e}")

        logging.info(f"Successfully seeded {total_rows_seeded} rows.")

    except Exception as e:
        logging.error(f"An error occurred during data seeding: {e}")


if __name__ == "__main__":
    create_table()
    seed_data()
