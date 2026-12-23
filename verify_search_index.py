
import os
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient

endpoint = os.environ["AZURE_SEARCH_ENDPOINT"]
key = os.environ["AZURE_SEARCH_API_KEY"]
index_name = os.getenv("AZURE_SEARCH_INDEX_NAME", "books-index")

client = SearchClient(
    endpoint=endpoint,
    index_name=index_name,
    credential=AzureKeyCredential(key)
)

print("Azure AI Search document count:", client.get_document_count())

results = client.search(search_text="*", include_total_count=True)

for book in results:
    print(
        book["book_id"],
        book["title"],
        book["author"]
    )
