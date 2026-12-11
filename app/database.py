
import streamlit as st

from sqlalchemy import create_engine
from sqlalchemy.engine import URL


@st.cache_resource
def get_database_engine():

    connection_url = URL.create(
        drivername="mysql+pymysql",
        username="root",
        password=st.secrets["mysql"]["password"],
        host="localhost",
        port=3306,
        database="corporate_distress_db"
    )

    engine = create_engine(connection_url)

    return engine
