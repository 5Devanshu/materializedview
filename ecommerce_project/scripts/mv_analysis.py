# mv_analysis.py

import pandas as pd
from sqlalchemy import create_engine
import time
import plotly.express as px
import plotly.io as pio
from sqlalchemy import text
import os
from dotenv import load_dotenv

pio.templates.default = "plotly_white"

def analyze_materialized_view(db_uri):
    """
    Refreshes and queries a materialized view, compares runtime with a normal query,
    and displays results with Plotly visualizations.

    Args:
        db_uri (str): The SQLAlchemy database URI for PostgreSQL.
    """
    print("Starting materialized view analysis...")

    # Load environment variables from .env file
    load_dotenv()
    engine = create_engine(db_uri)

    # 1. Normal Query
    query_normal = """
    SELECT
        t.year,
        t.month,
        c.country,
        COUNT(f.invoice_no) AS total_orders,
        SUM(f.quantity * f.unit_price) AS total_sales
    FROM fact_sales f
    JOIN dim_customer c ON f.customer_id = c.customer_id
    JOIN dim_time t ON f.time_id = t.time_id
    GROUP BY t.year, t.month, c.country;
    """

    start = time.time()
    df_normal = pd.read_sql(query_normal, engine)
    normal_time = time.time() - start
    print(f"Normal Query Runtime: {round(normal_time, 3)} sec")

    # 2. Materialized View Query
    print("Refreshing materialized view...")
    with engine.connect() as connection:
        connection.execute(text("REFRESH MATERIALIZED VIEW mv_sales_summary;"))
    print("Materialized view refreshed.")

    query_mv = "SELECT * FROM mv_sales_summary;"
    start = time.time()
    df_mv = pd.read_sql(query_mv, engine)
    mv_time = time.time() - start
    print(f"MV Query Runtime: {round(mv_time, 3)} sec")

    # 3. Compare Runtime
    print("\n--- Runtime Comparison ---")
    print(f"Normal Query Runtime: {round(normal_time, 3)} sec")
    print(f"MV Query Runtime: {round(mv_time, 3)} sec")

    # 4. Display Results
    print("\n--- Query Results ---")
    print("Normal Query Results:\n", df_normal.head())
    print("\nMaterialized View Results:\n", df_mv.head())

    # 5. Plotly Visualizations
    print("\nGenerating Plotly visualizations...")

    # Sales Trend per Country
    fig_country_sales = px.line(
        df_mv.sort_values(by=['year', 'month']),
        x=df_mv['year'].astype(str) + '-' + df_mv['month'].astype(str),
        y="total_sales",
        color="country",
        title="Total Sales Trend by Country (Materialized View)"
    )
    fig_country_sales.update_layout(xaxis_title="Year-Month", yaxis_title="Total Sales")
    fig_country_sales.show()

    # Total Orders per Month
    df_monthly_orders = df_mv.groupby(['year', 'month']).agg(total_orders=('total_orders', 'sum')).reset_index()
    fig_monthly_orders = px.bar(
        df_monthly_orders.sort_values(by=['year', 'month']),
        x=df_monthly_orders['year'].astype(str) + '-' + df_monthly_orders['month'].astype(str),
        y="total_orders",
        title="Total Orders per Month (Materialized View)"
    )
    fig_monthly_orders.update_layout(xaxis_title="Year-Month", yaxis_title="Total Orders")
    fig_monthly_orders.show()
    print("Visualizations generated.")

if __name__ == "__main__":
    # Example usage:
    load_dotenv()
    DB_URI = f"postgresql://postgres:{os.getenv('POSTGRES_PASSWORD')}@localhost:5432/ecommerce_db"
    analyze_materialized_view(DB_URI)
