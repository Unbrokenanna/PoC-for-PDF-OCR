import json
import logging
import os

import azure.functions as func
from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.core.credentials import AzureKeyCredential
from azure.storage.blob import BlobServiceClient

app = func.FunctionApp()


@app.blob_trigger(
    arg_name="inputblob",
    path="input-pdf/{name}",
    connection="AzureWebJobsStorage",
)
def process_pdf(inputblob: func.InputStream):
    logging.info("PDF OCR function triggered")
    logging.info("Blob name: %s", inputblob.name)
    logging.info("Blob size: %s bytes", inputblob.length)
    logging.info("Processing file: %s", inputblob.name)

    file_name = inputblob.name.split("/")[-1]
    output_name = file_name.rsplit(".", 1)[0] + ".json"

    endpoint = os.environ["DOCUMENT_INTELLIGENCE_ENDPOINT"]
    key = os.environ["DOCUMENT_INTELLIGENCE_KEY"]
    storage_connection = os.environ["AzureWebJobsStorage"]
    output_container_name = os.environ.get("OUTPUT_CONTAINER_NAME", "output-json")
    # ---- Reads PDF ----
    pdf_content = inputblob.read()

    document_client = DocumentIntelligenceClient(
        endpoint=endpoint,
        credential=AzureKeyCredential(key),
    )
    # ---- OCR API call ----
    poller = document_client.begin_analyze_document(
        model_id="prebuilt-read",
        body=pdf_content,
        content_type="application/pdf",
    )

    result = poller.result()
    result_json = result.as_dict()

    # ---- Extract text for classification ----
    extracted_text = ""

    if "content" in result_json:
        extracted_text = result_json["content"]
    else:
        # fallback: build text from pages
        for page in result_json.get("pages", []):
            for line in page.get("lines", []):
                extracted_text += line.get("content", "") + " "

    text_lower = extracted_text.lower()

    # ---- Classification logic ----
    if "invoice" in text_lower:
        folder = "invoices"
        doc_type = "invoice"
    elif "betterme" in text_lower:
        folder = "company-data"
        doc_type = "company-data"
    else:
        folder = "unknown"
        doc_type = "unknown"

    logging.info("Document classified as: %s", doc_type)

    # ---- Output path ----
    output_name = f"{folder}/{output_name}.json"

    # ---- Save to Blob ----
    blob_service_client = BlobServiceClient.from_connection_string(storage_connection)
    output_container = blob_service_client.get_container_client(output_container_name)

    output_container.upload_blob(
        name=output_name,
        data=json.dumps(result_json, indent=2),
        overwrite=True,
    )

    logging.info("OCR JSON saved to output-json/%s", output_name)