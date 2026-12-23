
from azure.storage.blob import BlobServiceClient
from PIL import Image
from io import BytesIO

service = BlobServiceClient.from_connection_string(
    "UseDevelopmentStorage=true"
)

original_name = "final-f6-test-book-cover.jpg"
processed_name = "final-f6-test-book-cover_thumbnail.jpg"

# Verify original image
original_container = service.get_container_client("book-covers")
original_blob = original_container.get_blob_client(original_name)

assert original_blob.exists(), "Original image not found"

print("PASS: Original image exists.")

# Verify processed thumbnail
processed_container = service.get_container_client("processed-covers")
processed_blob = processed_container.get_blob_client(processed_name)

assert processed_blob.exists(), "Processed thumbnail not found"

image_bytes = processed_blob.download_blob().readall()
image = Image.open(BytesIO(image_bytes))

assert image.size == (300, 450), "Incorrect thumbnail dimensions"
assert image.format == "JPEG", "Incorrect image format"

print("PASS: Processed thumbnail exists.")
print(f"PASS: Dimensions: {image.size}")
print(f"PASS: Format: {image.format}")

print("\nF6 END-TO-END TEST PASSED.")
