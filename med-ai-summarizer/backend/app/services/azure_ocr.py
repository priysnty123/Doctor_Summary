from azure.ai.formrecognizer import DocumentAnalysisClient
from azure.core.credentials import AzureKeyCredential
from app.config import AZURE_ENDPOINT, AZURE_KEY

# Azure client
azure_client = None
if AZURE_ENDPOINT and AZURE_KEY:
    azure_client = DocumentAnalysisClient(
        endpoint=AZURE_ENDPOINT,
        credential=AzureKeyCredential(AZURE_KEY)
    )

def azure_extract_layout(content: bytes) -> str:
    """
    Extracts structured text using Azure Layout Model.
    Best for medical tables (CBC, LFT, KFT, etc.)
    """
    if not azure_client:
        return "[Azure OCR Error] Azure credentials not configured"

    try:
        poller = azure_client.begin_analyze_document(
            model_id="prebuilt-layout",
            document=content
        )
        result = poller.result()

        full_text = ""

        for page in result.pages:
            for line in page.lines:
                full_text += line.content + "\n"

        return full_text.strip()

    except Exception as e:
        return f"[Azure OCR Error] {str(e)}"
