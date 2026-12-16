"""UrbanStyle Dashboard: andmete laadimine Supabase'ist."""

import os

import pandas as pd
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

supabase = create_client(
    os.environ["SUPABASE_URL"],
    os.environ["SUPABASE_KEY"],
)

supabase.auth.sign_in_with_password({
    "email": os.environ["SUPABASE_EMAIL"],
    "password": os.environ["SUPABASE_PASSWORD"],
})


def load_all(table, key):
    """Laadi terve tabel 1 000 rea kaupa."""
    rows = []
    start = 0

    while True:
        batch = (
            supabase.table(table)
            .select("*")
            .order(key)
            .range(start, start + 999)
            .execute()
            .data
        )

        rows.extend(batch)

        if len(batch) < 1000:
            return pd.DataFrame(rows)

        start += 1000


def load_sales():
    """Laadi müügiandmed."""
    return load_all("sales", "id")


def load_customers():
    """Laadi kliendiandmed."""
    return load_all("customers", "customer_id")


def load_products():
    """Laadi tooteandmed."""
    return load_all("products", "product_id")


def load_sales_with_details():
    """Lisa müügiandmetele toote- ja kliendiinfo."""
    df_sales = load_sales()
    df_products = load_products()
    df_customers = load_customers()

    df = df_sales.merge(
        df_products[["product_id", "product_name", "category"]],
        on="product_id",
        how="left",
    )

    return df.merge(
        df_customers[["customer_id", "city", "first_name", "last_name"]],
        on="customer_id",
        how="left",
    )
