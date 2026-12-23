
from azure.storage.blob import BlobServiceClient

service = BlobServiceClient.from_connection_string(
    "UseDevelopmentStorage=true"
)

container = service.get_container_client("book-covers")

file_path = "sample_book_cover.jpg"
blob_name = "final-f6-test-book-cover.jpg"

with open(file_path, "rb") as image:
    container.upload_blob(
        name=blob_name,
        data=image,
        overwrite=True
    )

print("Trigger test image uploaded successfully.")
print(f"Blob name: {blob_name}")
