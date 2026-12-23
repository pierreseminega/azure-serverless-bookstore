
from azure.storage.blob import BlobServiceClient
from image_processor import process_book_cover

CONNECTION_STRING = "UseDevelopmentStorage=true"

service = BlobServiceClient.from_connection_string(
    CONNECTION_STRING
)

# Download the original image
container = service.get_container_client("book-covers")

blob_name = "azure-serverless-book-cover.jpg"

blob_client = container.get_blob_client(blob_name)

blob_bytes = blob_client.download_blob().readall()

print("Original image downloaded successfully.")

# Process the image
result = process_book_cover(blob_name, blob_bytes)

print("\nProcessing result:")
print(result)

print("\nF6 image processing test completed.")