import logging
import os
import json
from datetime import datetime
import requests
import azure.functions as func
from azure.storage.filedatalake import DataLakeServiceClient

ADLS_ACCOUNT_URL = os.environ["ADLS_ACCOUNT_URL"]
ADLS_FILESYSTEM = os.environ["ADLS_FILESYSTEM"]
ADLS_DIRECTORY = os.environ.get("ADLS_DIRECTORY", "weather")

WEATHER_API_URL = os.environ["WEATHER_API_URL"]

def write_json_to_adls(data, filename):
    service_client = DataLakeServiceClient(account_url=ADLS_ACCOUNT_URL, credential=os.environ["AZURE_STORAGE_KEY"])
    fs_client = service_client.get_file_system_client(file_system=ADLS_FILESYSTEM)
    dir_client = fs_client.get_directory_client(ADLS_DIRECTORY)
    file_client = dir_client.create_file(filename)
    json_bytes = json.dumps(data).encode("utf-8")
    file_client.append_data(json_bytes, offset=0, length=len(json_bytes))
    file_client.flush_data(len(json_bytes))
    logging.info(f"Written Weather file: {ADLS_DIRECTORY}/{filename}")

def main(req: func.HttpRequest) -> func.HttpResponse:
    logging.info("Weather ingestion triggered via HTTP")
    try:
        response = requests.get(WEATHER_API_URL)
        response.raise_for_status()
        data = response.json()
        filename = f"{datetime.utcnow().strftime('%Y-%m-%d_%H-%M')}.json"
        write_json_to_adls(data, filename)
        return func.HttpResponse(f"Weather data ingested successfully: {filename}", status_code=200)
    except Exception as e:
        logging.error(f"Weather ingestion failed: {e}")
        return func.HttpResponse(f"Weather ingestion failed: {e}", status_code=500)
