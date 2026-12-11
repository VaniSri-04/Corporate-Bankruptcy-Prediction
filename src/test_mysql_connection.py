
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

username = "root"
from pathlib import Path
import tomllib

secrets_path = (
    Path(__file__).resolve().parents[1]
    / ".streamlit"
    / "secrets.toml"
)

with open(secrets_path, "rb") as file:
    secrets = tomllib.load(file)

password = secrets["mysql"]["password"]

connection_url = URL.create(
    drivername="mysql+pymysql",
    username=username,
    password=password,
    host="localhost",
    port=3306,
    database="corporate_distress_db"
)

try:
    engine = create_engine(connection_url)

    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT DATABASE(), VERSION()")
        )
        database_name, mysql_version = result.fetchone()

        print("MySQL connection successful!")
        print("Database:", database_name)
        print("MySQL version:", mysql_version)

except Exception as error:
    print("MySQL connection failed:", error)
