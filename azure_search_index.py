
import os

from dotenv import load_dotenv
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex,
    SearchableField,
    SimpleField,
    SearchFieldDataType
)

load_dotenv()
def get_search_clients():
    endpoint = os.getenv("SEARCH_ENDPOINT")
    key = os.getenv("SEARCH_ADMIN_KEY")
    index_name = os.getenv("SEARCH_INDEX_NAME", "books-index")

    if not endpoint or not key:
        raise ValueError("Azure AI Search settings are missing.")

    credential = AzureKeyCredential(key)

    index_client = SearchIndexClient(
        endpoint=endpoint,
        credential=credential
    )

    search_client = SearchClient(
        endpoint=endpoint,
        index_name=index_name,
        credential=credential
    )

    return index_client, search_client, index_name


def create_books_index():
    index_client, _, index_name = get_search_clients()

    try:
        existing_index = index_client.get_index(index_name)
        print("Existing index found:", existing_index.name)
        print("Preserving existing index schema.")
        return existing_index

    except Exception as error:
        from azure.core.exceptions import ResourceNotFoundError

        if not isinstance(error, ResourceNotFoundError):
            raise

    # Create the index only if it does not exist.
    fields = [
        SimpleField(
            name="book_id",
            type=SearchFieldDataType.String,
            key=True
        ),
        SearchableField(
            name="title",
            type=SearchFieldDataType.String
        ),
        SearchableField(
            name="author",
            type=SearchFieldDataType.String
        ),
        SearchableField(
            name="category",
            type=SearchFieldDataType.String
        ),
        SimpleField(
            name="price",
            type=SearchFieldDataType.Double,
            filterable=True
        ),
        SimpleField(
            name="stock",
            type=SearchFieldDataType.Int32,
            filterable=True
        )
    ]

    index = SearchIndex(name=index_name, fields=fields)

    result = index_client.create_index(index)

    print("New search index created:", result.name)
    return result



def upsert_book(book):
    _, search_client, _ = get_search_clients()

    document = {
        "book_id": str(book["book_id"]),
        "title": book["title"],
        "author": book["author"],
        "category": book["category"],
        "price": float(book["price"]),
        "stock": int(book["stock"])
    }

    result = search_client.upload_documents(
        documents=[document]
    )

    if not result or not result[0].succeeded:
        raise RuntimeError("Failed to upload book to Azure AI Search.")

    return {
        "book_id": book["book_id"],
        "action": "updated"
    }
