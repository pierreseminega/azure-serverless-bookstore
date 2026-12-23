
from search_index import create_books_index

if __name__ == "__main__":
    index_name = create_books_index()
    print(f"Azure AI Search index ready: {index_name}")
