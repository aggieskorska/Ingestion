import logging
import os
import json
from datetime import datetime
import azure.functions as func
from azure.storage.filedatalake import DataLakeServiceClient
# from melcloud import MelCloudClient  # use appropriate Python client

ADLS_ACCOUNT_URL = os.environ["ADLS_ACCOUNT_URL"]
ADLS_FILESYSTEM = os.environ["ADLS_FILESYSTEM"]
ADLS_DIRECTORY = os.environ.get("ADLS_DIRECTORY", "heatpump")

MEL_USER = os.environ["MEL_USER"]
MEL_PASSWORD = os.environ["MEL_PASSWORD"]

def write_json_to_adls(data, filename):
    service_client = DataLakeServiceClient(account_url=ADLS_ACCOUNT_URL, credential=os.environ["AZURE_STORAGE_KEY"])
    fs_client = service_client.get_file_system_client(file_system=ADLS_FILESYSTEM)
    dir_client = fs_client.get_directory_client(ADLS_DIRECTORY)
    file_client = dir_client.create_file(filename)
    json_bytes = json.dumps(data).encode("utf-8")
    file_client.append_data(json_bytes, offset=0, length=len(json_bytes))
    file_client.flush_data(len(json_bytes))
    logging.info(f"Written Heat Pump file: {ADLS_DIRECTORY}/{filename}")

def main(req: func.HttpRequest) -> func.HttpResponse:
    logging.info("Heat Pump ingestion triggered via HTTP")
    try:
        # Replace with MELCloud client call
        data = {
            "temperature_flow": 45,
            "temperature_return": 40,
            "room_temps": {"living_room": 21, "bedroom": 20},
            "status": "ok"
        }
        filename = f"{datetime.utcnow().strftime('%Y-%m-%d_%H-%M')}.json"
        write_json_to_adls(data, filename)
        return func.HttpResponse(f"Heat Pump data ingested successfully: {filename}", status_code=200)
    except Exception as e:
        logging.error(f"Heat Pump ingestion failed: {e}")
        return func.HttpResponse(f"Heat Pump ingestion failed: {e}", status_code=500)
