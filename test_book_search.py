
from azure_search_index import get_search_clients

_, search_client, _ = get_search_clients()

queries = [
    "Azure",
    "Programming",
    "Databases"
]

for query in queries:
    print(f"\nSearch query: {query}")

    results = search_client.search(search_text=query)

    for result in results:
        print(
            f"ID: {result['book_id']} | "
            f"Title: {result['title']} | "
            f"Author: {result['author']}"
        )
