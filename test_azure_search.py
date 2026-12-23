
from azure_search_index import create_books_index, get_search_clients

if __name__ == "__main__":
    create_books_index()

    _, search_client, index_name = get_search_clients()

    print("Index:", index_name)

    results = list(
        search_client.search(search_text="*")
    )

    print("Documents found:", len(results))

    for book in results:
        print(book)
