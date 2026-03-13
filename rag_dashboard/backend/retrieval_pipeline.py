import os
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings, HuggingFaceEndpoint
from langchain_ollama import ChatOllama
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from dotenv import load_dotenv

from tavily import TavilyClient

load_dotenv()

# === CONFIGURATION ===
persistent_directory = "db/chroma_db"

# Initialize embeddings
print("Loading embeddings model...")
embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# Connect to vector store # Instance of DB
print("Connecting to ChromaDB...")
db = Chroma(
    persist_directory=persistent_directory,
    embedding_function=embedding_model,
    collection_metadata={"hnsw:space": "cosine"}  
)

# Initialize LLM
print("Loading LLM model...")
model = ChatOllama(
    model="phi3:mini",
    temperature=0.7,
    num_predict=512,
)

# model = ChatOpenAI(
#     model="gpt-3.5-turbo",  # or "gpt-3.5-turbo-16k" for longer context
#     temperature=0.7,
#     max_tokens=512,
#     openai_api_key=os.getenv("OPENAI_API_KEY")
# )

print("✅ RAG pipeline loaded successfully!")

# === HELPER FUNCTIONS ===
def retrieve_documents(query, k=5):
    """Retrieve relevant documents for a query"""
    retriever = db.as_retriever(search_kwargs={"k": k})
    # Suggested alternative retrieval strategies:
#     retriever = db.as_retriever(
#     search_type="mmr",
#     search_kwargs={
#         "k": request.k,
#         "fetch_k": 20
#     }
# )
    return retriever.invoke(query)

def generate_answer(query, relevant_docs):
    """Generate answer from retrieved documents"""
    combined_input = f"""Based on the following documents, please answer this question: {query}
Documents:
{chr(10).join([f"- {doc.page_content}" for doc in relevant_docs])}

Please provide a clear, helpful answer using only the information from these documents."""
    
    messages = [
        SystemMessage(content="You are a helpful assistant."),
        HumanMessage(content=combined_input),
    ]
    result = model.invoke(messages)
    return result.content

def query_rag(query, k=5):
    """Complete RAG query: retrieve + generate"""
    docs = retrieve_documents(query, k)
    answer = generate_answer(query, docs)
    return answer, docs


# tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

# def web_search(query):
#     """Search the web using Tavily"""
    
#     response = tavily.search(
#         query=query,
#         max_results=3
#     )

#     results = []
#     for r in response["results"]:
#         results.append(r["content"])

#     return "\n".join(results)

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

def understand_query_from_web(query):
    """Search web to understand query meaning"""

    response = tavily.search(
        query=query,
        max_results=3
    )

    web_text = "\n".join([r["content"] for r in response["results"]])

    return web_text

def expand_query(original_query, web_context):
    """Use LLM to rewrite query based on web understanding"""

    prompt = f"""
User query:
{original_query}

Web explanation:
{web_context}

Rewrite the query so it can retrieve similar documents from an internal knowledge base.
Only output the improved query.
"""

    messages = [
        SystemMessage(content="You improve search queries."),
        HumanMessage(content=prompt)
    ]

    result = model.invoke(messages)

    return result.content.strip()

# === THIS BLOCK ONLY RUNS WHEN YOU EXECUTE THIS FILE DIRECTLY ===
if __name__ == "__main__":
    # Test query
    test_query = "In what year did Tesla begin production of the Roadster?"
    
    print(f"\n🔍 Test Query: {test_query}")
    print("-" * 50)
    
    # Retrieve documents
    docs = retrieve_documents(test_query, k=5)
    
    print(f"\n📚 Found {len(docs)} relevant documents:")
    for i, doc in enumerate(docs, 1):
        print(f"\n--- Document {i} ---")
        print(f"Source: {doc.metadata.get('source', 'unknown')}")
        print(f"Content: {doc.page_content[:200]}...")
    
    # Generate answer
    print("\n🤔 Generating answer...")
    answer = generate_answer(test_query, docs)
    
    print(f"\n💡 Answer: {answer}")
    




# from langchain_chroma import Chroma
# # from langchain_openai import OpenAIEmbeddings
# from langchain_huggingface import HuggingFaceEmbeddings,HuggingFaceEndpoint
# from langchain_ollama import ChatOllama 
# from dotenv import load_dotenv

# # for LLM to give a helpful answer
# from langchain_openai import ChatOpenAI
# from langchain_core.messages import SystemMessage, HumanMessage

# load_dotenv()

# persistent_directory = "db/chroma_db"

# # Load embeddings and vector store
# # embedding_model = OpenAIEmbeddings(model="text-embedding-3-small")
# embedding_model = HuggingFaceEmbeddings(
#     model_name="sentence-transformers/all-MiniLM-L6-v2"
# )
# # Instance of DB
# db = Chroma(
#     persist_directory=persistent_directory,
#     embedding_function=embedding_model,
#     collection_metadata={"hnsw:space": "cosine"}  
# )

# # Search for relevant documents
# # query = "How much did Microsoft pay to acquire GitHub?"
# # query = "Which island does SpaceX lease for its launch site in Pacific?"
# query = "In what year did Tesla begin production of the Roadster?"


# retriever = db.as_retriever(search_kwargs={"k": 5})
# # This k means return top5 most relevant chunks based on cosine similarity

# # retriever = db.as_retriever(
# #     search_type="similarity_score_threshold",
# #     search_kwargs={
# #         "k": 5,
# #         "score_threshold": 0.3  # Only return chunks with cosine similarity ≥ 0.3
# #     }
# # )

# relevant_docs = retriever.invoke(query)

# print(f"User Query: {query}")
# # Display results
# print("--- Context ---")
# for i, doc in enumerate(relevant_docs, 1):
#     print(f"Document {i}:\n{doc.page_content}\n")

# # Combine the retrieved documents into a single context string
# combined_input = f"""Based on the following documents, please answer this question: {query}
# Documents:
# {chr(10).join([f"- {doc.page_content}" for doc in relevant_docs])}

# Please provide a clear, helpful answer using only the information from these documents. If you can't find the answer in the documents, say "I don't have enough information to answer that question based on the provided documents."
# """

# # Create a ChatOpenAI model
# # model = ChatOpenAI(model="gpt-4o")
# # model = HuggingFaceEndpoint(
# #     repo_id="HuggingFaceH4/zephyr-7b-beta",
# #     huggingfacehub_api_token="os.getenv("HF_TOKEN")",  # Pass token directly
# #     temperature=0.7,
# #     max_new_tokens=512
# # )

# model = ChatOllama(
#     model="phi3:mini",  # or "mistral:7b", "llama3.2:3b", etc.
#     temperature=0.7,
#     num_predict=512,  # max tokens to generate
# )

# # Define the messages for the model
# messages = [
#     SystemMessage(content="You are a helpful assistant."),
#     HumanMessage(content=combined_input),
# ]

# # Invoke the model with the combined input
# result = model.invoke(messages)

# # Display the full result and content only
# print("\n--- Generated Response ---")
# # print("Full result:")
# # print(result)
# print("Content only:")
# print(result.content)

# # Questions: 

# # 1. "What was NVIDIA's first graphics accelerator called?"
# # 2. "Which company did NVIDIA acquire to enter the mobile processor market?"
# # 3. "What was Microsoft's first hardware product release?"
# # 4. "How much did Microsoft pay to acquire GitHub?"
# # 5. "In what year did Tesla begin production of the Roadster?"
# # 6. "Who succeeded Ze'ev Drori as CEO in October 2008?"
# # 7. "What was the name of the autonomous spaceport drone ship that achieved the first successful sea landing?"
# # 8. "What was the original name of Microsoft before it became Microsoft?"

