from azure.storage.blob import BlobServiceClient

service = BlobServiceClient.from_connection_string(
    "UseDevelopmentStorage=true"
)

container = service.get_container_client("book-covers")

print("Uploaded book covers:")

for blob in container.list_blobs():
    print(
        f"Name: {blob.name}, "
        f"Size: {blob.size} bytes"
    )