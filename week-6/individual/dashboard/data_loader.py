"""Laadi UrbanStyle'i analüüsiks vajalikud müügi- ja tooteveerud."""

import os
from functools import lru_cache

import pandas as pd
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()


@lru_cache(maxsize=1)
def get_client():
    client = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_KEY"])
    client.auth.sign_in_with_password({
        "email": os.environ["SUPABASE_EMAIL"],
        "password": os.environ["SUPABASE_PASSWORD"],
    })
    return client


def load_all(table, key, columns):
    rows = []
    start = 0
    while True:
        batch = (
            get_client().table(table).select(",".join(columns))
            .order(key).range(start, start + 999).execute().data
        )
        rows.extend(batch)
        if len(batch) < 1000:
            return pd.DataFrame.from_records(rows, columns=columns)
        start += 1000


def load_sales():
    return load_all("sales", "id", ("sale_date", "store_location", "product_id", "total_price"))


def load_products():
    return load_all("products", "product_id", ("product_id", "product_name"))
