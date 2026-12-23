
import json
import os

from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchFieldDataType,
    SearchIndex,
    SearchableField,
    SimpleField,
)

INDEX_NAME = os.getenv("AZURE_SEARCH_INDEX_NAME", "books-index")
INDEX_FILE = "local_search_index.json"


def get_search_endpoint():
    return os.getenv("AZURE_SEARCH_ENDPOINT")


def get_search_credential():
    key = os.getenv("AZURE_SEARCH_API_KEY")
    if not key:
        raise ValueError("AZURE_SEARCH_API_KEY is not configured.")
    return AzureKeyCredential(key)


def create_books_index():
    endpoint = get_search_endpoint()

    if not endpoint:
        raise ValueError("AZURE_SEARCH_ENDPOINT is not configured.")

    index_client = SearchIndexClient(
        endpoint=endpoint,
        credential=get_search_credential()
    )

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
            filterable=True,
            sortable=True
        ),
        SimpleField(
            name="stock",
            type=SearchFieldDataType.Int32,
            filterable=True,
            sortable=True
        )
    ]

    index = SearchIndex(name=INDEX_NAME, fields=fields)
    index_client.create_or_update_index(index)

    return INDEX_NAME


def upsert_book(book):
    endpoint = get_search_endpoint()

    document = {
        "book_id": str(book["book_id"]),
        "title": book["title"],
        "author": book["author"],
        "category": book["category"],
        "price": float(book["price"]),
        "stock": int(book["stock"])
    }

    if endpoint:
        client = SearchClient(
            endpoint=endpoint,
            index_name=INDEX_NAME,
            credential=get_search_credential()
        )

        result = client.merge_or_upload_documents(documents=[document])

        if not result[0].succeeded:
            raise RuntimeError(
                f"Could not index book {document['book_id']}: "
                f"{result[0].error_message}"
            )

        return {
            "book_id": document["book_id"],
            "action": "updated",
            "index": INDEX_NAME
        }

    documents = load_index()
    documents = [
        item for item in documents
        if str(item["book_id"]) != document["book_id"]
    ]
    documents.append(document)
    save_index(documents)

    return {
        "book_id": document["book_id"],
        "action": "updated",
        "total_documents": len(documents)
    }


def load_index():
    if not os.path.exists(INDEX_FILE):
        return []

    with open(INDEX_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_index(documents):
    with open(INDEX_FILE, "w", encoding="utf-8") as file:
        json.dump(documents, file, indent=4, default=str)
