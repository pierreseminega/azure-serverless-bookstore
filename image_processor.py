
from io import BytesIO
from pathlib import PurePosixPath

from PIL import Image
from azure.storage.blob import BlobServiceClient
import os

STORAGE_CONNECTION_STRING = os.getenv(
    "STORAGE_CONNECTION_STRING",
    "UseDevelopmentStorage=true"
)

INPUT_CONTAINER = "book-covers"
OUTPUT_CONTAINER = "processed-covers"

def process_book_cover(blob_name: str, blob_bytes: bytes):
    """
    Resize an uploaded book cover and save the thumbnail
    in the processed-covers container.
    """

    print(f"Processing book cover: {blob_name}")

    # Open the uploaded image
    with Image.open(BytesIO(blob_bytes)) as image:
        image.verify()

    # Reopen the image for processing
    with Image.open(BytesIO(blob_bytes)) as image:
        image = image.convert("RGB")

        original_size = image.size

        # Resize while maintaining the original aspect ratio
        image.thumbnail((300, 450))

        thumbnail_size = image.size

        # Save the resized image in memory
        output_buffer = BytesIO()
        image.save(output_buffer, format="JPEG", quality=85)
        output_buffer.seek(0)

    # Generate output filename
    original_name = PurePosixPath(blob_name)
    output_name = f"{original_name.stem}_thumbnail.jpg"

    # Connect to Blob Storage
    service = BlobServiceClient.from_connection_string(
        STORAGE_CONNECTION_STRING
    )

    output_container = service.get_container_client(OUTPUT_CONTAINER)

    # Upload resized image
    output_container.upload_blob(
        name=output_name,
        data=output_buffer,
        overwrite=True
    )

    print(f"Original dimensions: {original_size}")
    print(f"Thumbnail dimensions: {thumbnail_size}")
    print(f"Processed image uploaded: {output_name}")

    return {
        "original_name": blob_name,
        "processed_name": output_name,
        "original_size": original_size,
        "thumbnail_size": thumbnail_size
    }
