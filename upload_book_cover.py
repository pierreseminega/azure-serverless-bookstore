
from azure.storage.blob import BlobServiceClient

CONNECTION_STRING = "UseDevelopmentStorage=true"

service = BlobServiceClient.from_connection_string(
    CONNECTION_STRING
)

container = service.get_container_client("book-covers")

file_path = "sample_book_cover.jpg"
blob_name = "azure-serverless-book-cover.jpg"

with open(file_path, "rb") as image:
    container.upload_blob(
        name=blob_name,
        data=image,
        overwrite=True
    )

print("Book cover uploaded successfully.")
print(f"Container: book-covers")
print(f"Blob name: {blob_name}")