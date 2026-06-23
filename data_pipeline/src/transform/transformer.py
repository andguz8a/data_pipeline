#transforma los datos extraídos de la API y los guarda en un archivo CSV.
import pandas as pd

def transform_users():

    df = pd.read_json("data/raw/users.json")

    df = df[
        [
            "id",
            "name",
            "email",
            "phone"
        ]
    ]

    df.columns = [
        "user_id",
        "full_name",
        "email",
        "phone"
    ]

    df.to_csv(
        "data/processed/users.csv",
        index=False
    )

    print("Datos transformados")