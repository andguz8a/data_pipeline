# carga a postgreSQL
import pandas as pd
from sqlalchemy import create_engine

from src.config.settings import (
    DB_HOST,
    DB_PORT,
    DB_NAME,
    DB_USER,
    DB_PASSWORD
)

def load_users():

    df = pd.read_csv(
        "data/processed/users.csv"
    )

    engine = create_engine(
        f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )

    df.to_sql(
        "dim_users",
        engine,
        if_exists="replace",
        index=False
    )

    print("Datos cargados")