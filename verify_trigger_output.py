
from azure.storage.blob import BlobServiceClient
from PIL import Image
from io import BytesIO

service = BlobServiceClient.from_connection_string(
    "UseDevelopmentStorage=true"
)

container = service.get_container_client("processed-covers")

blob_name = "trigger-test-book-cover-02_thumbnail.jpg"

blob_client = container.get_blob_client(blob_name)

image_bytes = blob_client.download_blob().readall()

image = Image.open(BytesIO(image_bytes))

print("Automatic Blob trigger test:")
print(f"Output image: {blob_name}")
print(f"Dimensions: {image.size}")
print(f"Format: {image.format}")

assert image.size == (300, 450)
assert image.format == "JPEG"

print("F6 automatic processing verified successfully.")