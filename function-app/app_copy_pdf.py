import json
import logging
import os
from io import BytesIO
from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.core.credentials import AzureKeyCredential
from azure.storage.blob import BlobServiceClient

logging.basicConfig(level=logging.INFO)

def load_local_settings():
    local_dir = os.path.dirname(__file__)
    path = os.path.join(local_dir, "local.settings.json")
    with open(path) as f:
        data = json.load(f)
        values = data.get("Values", {})
        for key, value in values.items():
            os.environ[key] = value

def process_all_pdfs():
    # Azure storage connection string
    storage_connection = os.environ["AZURE_STORAGE_CONNECTION_STRING"]
    # Azure AI Document Intelligence endpoint URL
    endpoint = os.environ["DOCUMENT_INTELLIGENCE_ENDPOINT"]
    # Azure AI Document Intelligence API key
    key = os.environ["DOCUMENT_INTELLIGENCE_KEY"]
    # Container where input PDF files are stored
    input_container_name = "input-pdf"
    # Container where OCR JSON output will be saved
    output_container_name = "output-json"
    # Create Azure Blob Storage client
    blob_service_client = BlobServiceClient.from_connection_string(storage_connection)
    # Connect to input container
    input_container = blob_service_client.get_container_client(input_container_name)
    # Connect to output container
    output_container = blob_service_client.get_container_client(output_container_name)
    # Create Azure Document Intelligence client
    # This client will send PDFs to OCR service
    document_client = DocumentIntelligenceClient(
        endpoint=endpoint,
        credential=AzureKeyCredential(key),
    )
    # Loop through all files inside input-pdf container
    for blob in input_container.list_blobs():
        # Skip files that are not PDFs
        if not blob.name.lower().endswith(".pdf"):
            logging.info("Skipping non-PDF file: %s", blob.name)
            continue

        logging.info("Processing PDF: %s", blob.name)
        # Get blob client for current file
        blob_client = input_container.get_blob_client(blob.name)
        # Download PDF file content into memory
        pdf_content = blob_client.download_blob().readall()
        pdf_stream = BytesIO(pdf_content)
        # Send PDF to Azure Document Intelligence OCR service
        poller = document_client.begin_analyze_document(
            model_id="prebuilt-read",
            body=pdf_stream,
            content_type="application/pdf", )
        # Wait until OCR processing completes
        result = poller.result()
        # Convert OCR result into Python dictionary
        result_json = result.as_dict()
        # Extract file name only from full blob path
        file_name = blob.name.split("/")[-1]
        # Remove ".pdf" extension
        base_name = file_name.rsplit(".", 1)[0]
        output_name = f"{base_name}.json"
        # Upload OCR JSON result into output-json container
        output_container.upload_blob(
            name=output_name,
            data=json.dumps(result_json, indent=2),
            overwrite=True,
        )

        logging.info("Saved JSON to %s/%s", output_container_name, output_name)

if __name__ == "__main__":
    load_local_settings()
    process_all_pdfs()

