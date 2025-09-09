# star_schema_build.py

import pandas as pd
from sqlalchemy import create_engine
import psycopg2
import os
from dotenv import load_dotenv

def build_star_schema(db_uri, csv_path):
    """
    Loads data from a CSV, builds a star schema in Postgres, and inserts the data.

    Args:
        db_uri (str): The SQLAlchemy database URI for PostgreSQL.
        csv_path (str): The path to the raw CSV data file.
    """
    print("Starting star schema build process...")

    # 1. DB Connection
    # Load environment variables from .env file
    load_dotenv()
    engine = create_engine(db_uri)

    # 2. Load Raw CSV
    try:
        df = pd.read_csv(csv_path, encoding="ISO-8859-1")
        print("CSV data loaded successfully.")
    except FileNotFoundError:
        print(f"Error: CSV file not found at {csv_path}")
        return
    except Exception as e:
        print(f"Error loading CSV: {e}")
        return

    # Preview
    print("Preview of raw data:")
    print(df.head())

    # 3. Create Dimension Tables
    print("Creating dimension tables...")

    # dim_customer
    df_customer = df[['CustomerID', 'Country']].drop_duplicates().rename(
        columns={'CustomerID': 'customer_id', 'Country': 'country'}
    )
    df_customer['customer_name'] = "Unknown"  # (no names in dataset)
    df_customer.to_sql('dim_customer', engine, if_exists='append', index=False)
    print("dim_customer created.")

    # dim_time
    df_time = pd.DataFrame()
    df_time['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
    df_time['year'] = df_time['InvoiceDate'].dt.year
    df_time['month'] = df_time['InvoiceDate'].dt.month
    df_time['day'] = df_time['InvoiceDate'].dt.day
    df_time = df_time.drop_duplicates()
    df_time.to_sql('dim_time', engine, if_exists='append', index=False)
    print("dim_time created.")

    # dim_product
    df_product = df[['StockCode', 'Description', 'UnitPrice']].drop_duplicates().rename(
        columns={'StockCode': 'product_id', 'Description': 'description', 'UnitPrice': 'unit_price'}
    )
    df_product.to_sql('dim_product', engine, if_exists='append', index=False)
    print("dim_product created.")

    # 4. Create Fact Table
    print("Creating fact table...")
    df_fact = df.rename(columns={
        'InvoiceNo': 'invoice_no',
        'CustomerID': 'customer_id',
        'StockCode': 'product_id',
        'Quantity': 'quantity',
        'UnitPrice': 'unit_price'
    })
    df_fact = df_fact[['invoice_no', 'customer_id', 'product_id', 'Quantity', 'UnitPrice', 'InvoiceDate']]

    # Map time_id
    time_map = pd.read_sql("SELECT time_id, year, month, day FROM dim_time", engine)
    df_fact['InvoiceDate'] = pd.to_datetime(df_fact['InvoiceDate'])
    df_fact = df_fact.merge(
        time_map,
        left_on=[df_fact['InvoiceDate'].dt.year, df_fact['InvoiceDate'].dt.month, df_fact['InvoiceDate'].dt.day],
        right_on=[time_map['year'], time_map['month'], time_map['day']],
        how='left'
    )
    df_fact = df_fact.rename(columns={'time_id': 'time_id'})
    df_fact = df_fact[['invoice_no', 'customer_id', 'product_id', 'quantity', 'unit_price', 'time_id']]
    df_fact.to_sql('fact_sales', engine, if_exists='append', index=False)
    print("fact_sales created.")

    print("Star schema successfully loaded into Postgres!")

if __name__ == "__main__":
    # Example usage:
    load_dotenv()
    DB_URI = f"postgresql://postgres:{os.getenv('POSTGRES_PASSWORD')}@localhost:5432/ecommerce_db"
    CSV_PATH = "../data/data.csv" # Assuming data.csv is in ecommerce_project/data/
    build_star_schema(DB_URI, CSV_PATH)
