"""Azure Blob Storage client."""
import os
import logging
from azure.storage.blob import BlobServiceClient, ContentSettings

logger = logging.getLogger(__name__)

def _get_client():
    conn_str = os.environ.get("AZURE_STORAGE_CONNECTION_STRING", "")
    if not conn_str:
        raise EnvironmentError("AZURE_STORAGE_CONNECTION_STRING is not set.")
    return BlobServiceClient.from_connection_string(conn_str)

def upload_audio(local_path: str, blob_name: str) -> str:
    """Upload audio file to Azure Blob Storage, return public URL."""
    container = os.environ.get("AZURE_STORAGE_CONTAINER_NAME", "tracks")
    client     = _get_client()
    blob       = client.get_blob_client(container=container, blob=blob_name)

    with open(local_path, "rb") as f:
        blob.upload_blob(
            f,
            overwrite=True,
            content_settings=ContentSettings(content_type="audio/mpeg"),
        )

    logger.info("Uploaded %s to Azure: %s", local_path, blob.url)
    return blob.url
