
from azure.storage.blob import BlobServiceClient

CONNECTION_STRING = "UseDevelopmentStorage=true"

service = BlobServiceClient.from_connection_string(
    CONNECTION_STRING
)

containers = [
    "book-covers",
    "processed-covers"
]

for name in containers:
    container_client = service.get_container_client(name)

    if not container_client.exists():
        container_client.create_container()
        print(f"Created container: {name}")
    else:
        print(f"Container already exists: {name}")

print("\nBlob Storage setup completed.")
