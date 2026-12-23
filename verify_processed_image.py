
from azure.storage.blob import BlobServiceClient
from PIL import Image
from io import BytesIO

service = BlobServiceClient.from_connection_string(
    "UseDevelopmentStorage=true"
)

container = service.get_container_client("processed-covers")

blob_name = "azure-serverless-book-cover_thumbnail.jpg"

blob_client = container.get_blob_client(blob_name)

# Download the processed image
image_bytes = blob_client.download_blob().readall()

# Check its dimensions
image = Image.open(BytesIO(image_bytes))

print("Processed image verified successfully.")
print(f"Image filename: {blob_name}")
print(f"Image dimensions: {image.size}")
print(f"Image format: {image.format}")
print(f"Image size: {len(image_bytes)} bytes")

assert image.size == (300, 450)
assert image.format == "JPEG"

print("All verification tests passed.")
