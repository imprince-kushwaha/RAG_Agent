import os
from langchain_community.document_loaders import TextLoader, DirectoryLoader
from langchain_text_splitters import CharacterTextSplitter
# from langchain_openai import OpenAIEmbeddings
# Alternate embedding model for testing
# from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from dotenv import load_dotenv
load_dotenv()

def load_documents(docs_path="docs"):
    """Load all text files from the docs directory"""
    print(f"Loading documents from {docs_path}...")
    
    # Check if docs directory exists
    if not os.path.exists(docs_path):
        raise FileNotFoundError(f"The directory {docs_path} does not exist. Please create it and add your company files.")
    
    # Load all .txt files from the docs directory
    loader = DirectoryLoader( # Loads multiple files from a directory/folder
        path=docs_path,
        glob="*.txt",
        loader_cls=TextLoader, #  Loads a single text file
         loader_kwargs={'encoding': 'utf-8'}
    )
    
    documents = loader.load() # This returns a LIST of Document objects
     # Normalize metadata paths to use forward slashes for better cross-platform compatibility
    # for doc in documents:
    #     doc.metadata["source"] = doc.metadata["source"].replace("\\", "/")

    if len(documents) == 0:
        raise FileNotFoundError(f"No .txt files found in {docs_path}.")
    
   
    for i, doc in enumerate(documents[:2]):  # Show first 2 documents
        print(f"\nDocument {i+1}:")
        print(f"  Source: {doc.metadata['source']}")
        print(f"  Content length: {len(doc.page_content)} characters")
        print(f"  Content preview: {doc.page_content[:100]}...")
        print(f"  metadata: {doc.metadata}")

    return documents

# documents = [
#    Document(
#        page_content="Google is a technology company that specializes in internet-related services and products, including search engines, online advertising technologies, cloud computing, software, and hardware.",
#        metadata={'source': 'docs/google.txt'}
#    ),
# ]

def split_documents(documents, chunk_size=1000, chunk_overlap=0):
    #     # Without overlap (chunk_overlap=0)
    # Chunk 1: [Characters 0-1000]
    # Chunk 2: [Characters 1000-2000]
    # Chunk 3: [Characters 2000-3000]

    # # With overlap (chunk_overlap=200)
    # Chunk 1: [Characters 0-1000]
    # Chunk 2: [Characters 800-1800]  # Includes last 200 of Chunk 1
    # Chunk 3: [Characters 1600-2600]  # Includes last 200 of Chunk 2
    """Split documents into smaller chunks with overlap"""
    print("Splitting documents into chunks...")
    
    text_splitter = CharacterTextSplitter( # CharacterTextSplitter is a tool that breaks long documents into smaller, manageable pieces (chunks).
        chunk_size=chunk_size, 
        chunk_overlap=chunk_overlap
    )
    
    chunks = text_splitter.split_documents(documents)
    
    if chunks:
    
        for i, chunk in enumerate(chunks[:5]):
            print(f"\n--- Chunk {i+1} ---")
            print(f"Source: {chunk.metadata['source']}")
            print(f"Length: {len(chunk.page_content)} characters")
            print(f"Content:")
            print(chunk.page_content)
            print("-" * 50)
        
        if len(chunks) > 5:
            print(f"\n... and {len(chunks) - 5} more chunks")
    
    return chunks

def create_vector_store(chunks, persist_directory="db/chroma_db"):
    """Create and persist ChromaDB vector store"""
    print("Creating embeddings and storing in ChromaDB...")
        
    # embedding_model = OpenAIEmbeddings(model="text-embedding-3-small")

# HuggingFaceEmbeddings is a wrapper that lets you use any Hugging Face sentence transformer model to convert text into numerical
# vectors (embeddings).
    embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)
    
    # Create ChromaDB vector store
    print("--- Creating vector store ---")
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embedding_model,
        persist_directory=persist_directory, 
        collection_metadata={"hnsw:space": "cosine"}
    )
    print("--- Finished creating vector store ---")
    
    print(f"Vector store created and saved to {persist_directory}")
    return vectorstore


def main():
    print("Starting the ingestion pipeline...")

    # Step 1: Load documents
    documents = load_documents(docs_path="docs")
    # Step 2: Split documents into chunks
    print("\nSplitting documents into chunks...")

    # # Initialize the text splitter
    # text_splitter = CharacterTextSplitter(
    #     separator="\n\n",
    #     chunk_size=1000,
    #     chunk_overlap=200
    # )

    # # Split the documents
    # chunks = text_splitter.split_documents(documents)

    # print(f"Number of chunks created: {len(chunks)}")
    #     # Show first 2 chunks
    # for i, chunk in enumerate(chunks[:2]):
    #     print(f"\nChunk {i+1}:")
    #     print(f"  Source: {chunk.metadata['source']}")
    #     print(f"  Chunk content length: {len(chunk.page_content)} characters")
    #     print(f"  Chunk content preview: {chunk.page_content[:100]}...")
    #     print(f"  metadata: {chunk.metadata}")


# Step 2: Split into chunks
    chunks = split_documents(documents)
    # Step 3: Create vector store and persist
    vectorstore = create_vector_store(chunks,persist_directory="db/chroma_db")
    print("\n✅ Ingestion complete! Your documents are now ready for RAG queries.")
    return vectorstore

if __name__ == "__main__":
    main()