import clickhouse_connect
import pandas as pd
import streamlit as st
from config import CLICKHOUSE_HOST, CLICKHOUSE_PORT, CLICKHOUSE_USER, CLICKHOUSE_PASSWORD, CLICKHOUSE_DB

@st.cache_resource
def get_client():
    """Establishes a connection to ClickHouse."""
    try:
        client = clickhouse_connect.get_client(
            host=CLICKHOUSE_HOST,
            port=CLICKHOUSE_PORT,
            username=CLICKHOUSE_USER,
            password=CLICKHOUSE_PASSWORD,
            database=CLICKHOUSE_DB
        )
        return client
    except Exception as e:
        st.error(f"Failed to connect to ClickHouse: {e}")
        return None

def run_query(query, params=None):
    """Runs a query and returns a pandas DataFrame."""
    client = get_client()
    if client:
        try:
            # Remove trailing semicolon if present to avoid multi-statement errors
            if query.strip().endswith(';'):
                query = query.strip()[:-1]
                
            result = client.query_df(query, parameters=params)
            return result
        except Exception as e:
            st.error(f"Query failed: {e}")
            return pd.DataFrame()
    return pd.DataFrame()

def decode_fixed_string(df, columns):
    """Decodes FixedString columns in a DataFrame."""
    for col in columns:
        if col in df.columns:
            df[col] = df[col].apply(lambda x: x.decode('utf-8').strip('\x00') if isinstance(x, bytes) else x)
    return df
