# Consume la API y extrae los datos , guardándolos en un archivo JSON.
import requests
import json

from src.config.settings import API_URL

def extract_users():

    response = requests.get(API_URL)

    data = response.json()

    with open("data/raw/users.json", "w") as file:
        json.dump(data, file)

    print("Datos extraídos correctamente")