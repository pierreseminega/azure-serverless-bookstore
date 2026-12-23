
from azure_search_index import get_search_clients

index_client, _, index_name = get_search_clients()

index = index_client.get_index(index_name)

print("Index:", index.name)
print("\nExisting fields:")

for field in index.fields:
    print({
        "name": field.name,
        "type": str(field.type),
        "key": field.key,
        "searchable": field.searchable,
        "filterable": field.filterable
    })
