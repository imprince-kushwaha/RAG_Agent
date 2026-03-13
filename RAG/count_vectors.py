# count_vectors.py
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

db = Chroma(
    persist_directory="db/chroma_db",
    embedding_function=HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )
)

# Get collection and count
collection = db._collection
count = collection.count()

print("="*50)
print(f"🔢 TOTAL VECTORS: {count}")
print("="*50)

# Show sample
if count > 0:
    results = collection.get(limit=3, include=["metadatas"])
    print("\n📄 Sample sources:")
    for metadata in results['metadatas']:
        print(f"  - {metadata.get('source', 'Unknown')}")