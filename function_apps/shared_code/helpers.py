# import azure.functions as func
# from azure.storage.filedatalake import DataLakeServiceClient
# def write_json_to_adls(data, filename):
#     service_client = DataLakeServiceClient(account_url=ADLS_ACCOUNT_URL, credential=os.environ["AZURE_STORAGE_KEY"])
#     fs_client = service_client.get_file_system_client(file_system=ADLS_FILESYSTEM)
#     dir_client = fs_client.get_directory_client(ADLS_DIRECTORY)
#     file_client = dir_client.create_file(filename)
#     json_bytes = json.dumps(data).encode("utf-8")
#     file_client.append_data(json_bytes, offset=0, length=len(json_bytes))
#     file_client.flush_data(len(json_bytes))
#     logging.info(f"Written Solar file: {ADLS_DIRECTORY}/{filename}")