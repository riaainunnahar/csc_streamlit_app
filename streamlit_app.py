import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv
import plotly.express as px

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "password")
DB_NAME = os.getenv("DB_NAME", "electric_vehicles")
DB_PORT = os.getenv("DB_PORT", 3307)


@st.cache_resource
def get_engine():
    return create_engine(
        f"mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )


@st.cache_data
def load_data():
    engine = get_engine()
    query = (
        "SELECT * FROM vehicles LIMIT 1000"  # Limiting to 1000 rows for performance
    )
    df = pd.read_sql(query, engine)
    return df


def main():
    st.title("Electric Vehicle Analytics Dashboard")

    df = load_data()

    st.header("Distribution of Electric Vehicles by Model Year")
    year_counts = df["Model Year"].value_counts().sort_index()
    st.bar_chart(year_counts)

    st.header("Electric Vehicle Make Summary")
    make_counts = df["Make"].value_counts().head(10)
    st.bar_chart(make_counts)

    st.header("Top 10 Counties by Electric Vehicle Registrations")
    county_counts = df["County"].value_counts().head(10)
    st.bar_chart(county_counts)

    st.header("Distribution of Electric Range")
    fig = px.histogram(
        df, x="Electric Range", nbins=50, title="Distribution of Electric Range"
    )
    st.plotly_chart(fig)


if __name__ == "__main__":
    main()
