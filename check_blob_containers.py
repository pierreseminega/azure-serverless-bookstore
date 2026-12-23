from azure.storage.blob import BlobServiceClient

service = BlobServiceClient.from_connection_string(
    "UseDevelopmentStorage=true"
)

print("Containers currently available:")

for container in service.list_containers():
    print(container["name"])