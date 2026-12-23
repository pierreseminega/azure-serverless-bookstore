from azure.storage.blob import BlobServiceClient

service = BlobServiceClient.from_connection_string(
    "UseDevelopmentStorage=true"
)

container = service.get_container_client("processed-covers")

print("Images in processed-covers:")

for blob in container.list_blobs():
    print(f"{blob.name} - {blob.size} bytes")