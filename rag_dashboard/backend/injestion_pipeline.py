import os
from langchain_community.document_loaders import CSVLoader
from langchain_community.document_loaders import TextLoader, DirectoryLoader,PyPDFLoader, UnstructuredExcelLoader, UnstructuredWordDocumentLoader
# from langchain_text_splitters import CharacterTextSplitter
from langchain_text_splitters import RecursiveCharacterTextSplitter  # Better than CharacterTextSplitter
# from langchain_openai import OpenAIEmbeddings
# Alternate embedding model for testing
# from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from dotenv import load_dotenv
load_dotenv()

# Extended documents for excel,pdf,text,docx files
def load_documents(docs_path="docs"):
    print(f"Loading documents from {docs_path}...")

    if not os.path.exists(docs_path):
        raise FileNotFoundError(f"{docs_path} does not exist")

    documents = []

    # TXT
    txt_loader = DirectoryLoader(
        docs_path,
        glob="*.txt",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"}
    )
    documents.extend(txt_loader.load())

    # PDF
    pdf_loader = DirectoryLoader(
        docs_path,
        glob="*.pdf",
        loader_cls=PyPDFLoader
    )
    documents.extend(pdf_loader.load())

    # Excel
    excel_loader = DirectoryLoader(
        docs_path,
        glob="*.xlsx",
        loader_cls=UnstructuredExcelLoader
    )
    documents.extend(excel_loader.load())
    csv_loader = DirectoryLoader(
    docs_path,
    glob="**/*.csv",
    loader_cls=CSVLoader,
    # loader_kwargs={"encoding": "utf-8"}
)

    documents.extend(csv_loader.load())

    # Word files (.docx)
    word_loader = DirectoryLoader(
        docs_path,
        glob="**/*.docx",
        loader_cls=UnstructuredWordDocumentLoader
    )
    documents.extend(word_loader.load())

    # Word files (.doc)
    word_loader_doc = DirectoryLoader(
        docs_path,
        glob="**/*.doc",
        loader_cls=UnstructuredWordDocumentLoader
    )
    documents.extend(word_loader_doc.load())

    print(f"Loaded {len(documents)} documents")

    return documents

def split_documents(documents, chunk_size=1000, chunk_overlap=200):
    """Split documents into smaller chunks with overlap"""
    print("Splitting documents into chunks...")
    
    text_splitter = RecursiveCharacterTextSplitter( # CharacterTextSplitter is a tool that breaks long documents into smaller, manageable pieces (chunks).
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ".", " ", ""]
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


    # Step 2: Split into chunks
    chunks = split_documents(documents)
    # Step 3: Create vector store and persist
    vectorstore = create_vector_store(chunks,persist_directory="db/chroma_db")
    print("\n✅ Ingestion complete! Your documents are now ready for RAG queries.")
    return vectorstore

if __name__ == "__main__":
    main()