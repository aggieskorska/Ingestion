import logging
import os, sys
import json
from datetime import datetime
import azure.functions as func
from azure.storage.filedatalake import DataLakeServiceClient
from sunsynk.client import SunsynkClient
import asyncio

from shared_code.sunsynk import build_payload

ADLS_ACCOUNT_URL = os.environ["ADLS_ACCOUNT_URL"]
ADLS_FILESYSTEM = os.environ["ADLS_FILESYSTEM"]
ADLS_DIRECTORY = os.environ.get("ADLS_DIRECTORY", "solar")
SUNSYNK_USER = os.environ["SUNSYNK_USER"]
SUNSYNK_PASSWORD = os.environ["SUNSYNK_PASSWORD"]


def write_json_to_adls(data, filename):
    service_client = DataLakeServiceClient(account_url=ADLS_ACCOUNT_URL, credential=os.environ["AZURE_STORAGE_KEY"])
    fs_client = service_client.get_file_system_client(file_system=ADLS_FILESYSTEM)
    dir_client = fs_client.get_directory_client(ADLS_DIRECTORY)
    file_client = dir_client.create_file(filename)
    json_bytes = json.dumps(data).encode("utf-8")
    print("Writing data to ADLS...")
    print(f"Data: {data}")
    file_client.append_data(json_bytes, offset=0, length=len(json_bytes))
    file_client.flush_data(len(json_bytes))
    logging.info(f"Written Solar file: {ADLS_DIRECTORY}/{filename}")


async def get_data_from_sunsynk(client: SunsynkClient) -> dict:
    inverters = await client.get_inverters()
    for inverter in inverters:
            grid = await client.get_inverter_realtime_grid(inverter.sn)
            battery = await client.get_inverter_realtime_battery(inverter.sn)
            solar_pv = await client.get_inverter_realtime_input(inverter.sn)

    return build_payload(grid, battery, solar_pv)

def main(req: func.HttpRequest) -> func.HttpResponse:
    logging.info("Sunsynk Solar ingestion triggered via HTTP")
    logging.info("Starting Sunsynk Solar ingestion...")
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        client = SunsynkClient(SUNSYNK_USER, SUNSYNK_PASSWORD, "https://euapi.inteless.com")
        logging.info("Fetching inverter data from Sunsynk...")
        data = loop.run_until_complete(get_data_from_sunsynk(client))

        logging.info(f"Fetched data: {data}")
        filename = f"{datetime.utcnow().strftime('%Y-%m-%d_%H-%M')}.json"
        write_json_to_adls(data, filename)

        return func.HttpResponse(
            f"Solar data ingested successfully: {filename}",
            status_code=200
        )

    except Exception as e:
        logging.error(f"Solar ingestion failed: {e}")
        return func.HttpResponse(f"Solar ingestion failed: {e}", status_code=500)
