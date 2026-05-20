import os
import json
from azure.storage.blob import BlobServiceClient

def load_local_settings():
    local_dir = os.path.dirname(__file__)
    path = os.path.join(local_dir, "local.settings.json")
    with open(path) as f:
        data = json.load(f)
        values = data.get("Values", {})
        for key, value in values.items():
            os.environ[key] = value

load_local_settings()
AZURE_STORAGE_CONNECTION_STRING =  os.getenv("AZURE_STORAGE_CONNECTION_STRING")

CONTAINER_NAME = "input-pdf"
LOCAL_FOLDER = "/Users/annafedosova/PycharmProjects/PoC for PDF OCR/invoices"

blob_service_client = BlobServiceClient.from_connection_string(
    AZURE_STORAGE_CONNECTION_STRING
)

container_client = blob_service_client.get_container_client(CONTAINER_NAME)

for file_name in os.listdir(LOCAL_FOLDER):
    if not file_name.lower().endswith(".pdf"):
        continue

    local_file_path = os.path.join(LOCAL_FOLDER, file_name)

    print(f"Uploading {file_name}...")

    with open(local_file_path, "rb") as file_data:
        container_client.upload_blob(
            name=file_name,
            data=file_data,
            overwrite=True
        )

    print(f"Uploaded {file_name}")

print("All PDFs uploaded.")