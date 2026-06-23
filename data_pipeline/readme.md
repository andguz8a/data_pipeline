# 📊 Data Pipeline con Apache Airflow + Docker + Postgres

Este proyecto implementa un pipeline ETL usando Apache Airflow, Docker y PostgreSQL.  
Incluye extracción de datos desde una API, transformación y carga en base de datos.

---

# 🚀 Arquitectura del proyecto


data_pipeline/
│
├── dags/ # DAGs de Airflow
├── src/
│ ├── config/ # Configuración (API keys, settings)
│ ├── extract/ # Extracción de datos
│ ├── transform/ # Transformación de datos
│ └── load/ # Carga a base de datos
│
├── sql/ # Scripts SQL
├── data/ # Datos raw y clean
├── logs/ # Logs de Airflow
├── plugins/ # Plugins de Airflow
├── docker-compose.yml
└── .env


---

# ⚙️ Requisitos

- Docker
- Docker Compose
- Git

---

# 🐳 Levantar el proyecto (Windows / Linux)

## 1. Clonar repositorio

```bash
git clone https://github.com/andguz8a/data_pipeline.git
cd data_pipeline
2. Crear archivo .env (si no existe)

Ejemplo:

AIRFLOW_UID=50000
3. Levantar servicios
docker compose up -d
4. Ver estado de contenedores
docker ps

Debes ver:

airflow_webserver
airflow_scheduler
postgres_airflow
5. Acceder a Airflow

Abre en navegador:

http://localhost:8080

Usuario:

admin

Password:

admin

🧪 Ejecutar DAG
Entrar a Airflow UI
Activar el DAG
Click en "Trigger DAG"
Ver ejecución en Graph o Grid View

🧹 Detener el proyecto
docker compose down

Eliminar volúmenes (reset completo):

docker compose down -v

🐧 Ejecución en Linux (IMPORTANTE)

1. Instalar Docker
sudo apt update
sudo apt install docker.io docker-compose-plugin -y

2. Dar permisos a Docker (evitar sudo)
sudo usermod -aG docker $USER
newgrp docker

3. Clonar repositorio
git clone https://github.com/andguz8a/data_pipeline.git
cd data_pipeline

4. Levantar servicios
docker compose up -d

⚠️ Cambios necesarios en Linux (IMPORTANTE)
✔️ 1. Permisos de carpetas

Si Airflow no escribe logs o data:

sudo chmod -R 777 logs data
✔️ 2. UID en .env

En Linux usar:

AIRFLOW_UID=1000

En Windows puede ser:

AIRFLOW_UID=50000
✔️ 3. Evitar problemas de permisos

Si falla Airflow:

docker compose down -v
docker compose up -d
🧠 Posibles errores comunes
❌ DAG no aparece
Revisa imports
Verifica init.py en src
Reinicia scheduler
❌ ModuleNotFoundError
Usa imports tipo:
from src.config.settings import API_URL
❌ No carga Airflow UI
Verifica puerto 8080 libre
📌 Tecnologías usadas
Apache Airflow
Docker
PostgreSQL
Python
REST API