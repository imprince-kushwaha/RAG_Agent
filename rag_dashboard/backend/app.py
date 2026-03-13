# # backend/app.py
# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from pydantic import BaseModel
# import uvicorn
# import sys
# import os
# from typing import Optional
# import logging
# # for analytics
# from collections import Counter
# from datetime import datetime
# import statistics

# # Setup logging
# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger(__name__)

# # Path to your RAG code
# RAG_FOLDER_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
# logger.info(f"Looking for RAG code at: {RAG_FOLDER_PATH}")
# logger.info(f"Folder exists: {os.path.exists(RAG_FOLDER_PATH)}")

# # Using redis for fast temporary memory
# import redis
# import json
# from datetime import datetime

# # Redis connection
# redis_client = redis.Redis(
#     host="localhost",
#     port=6379,
#     decode_responses=True
# )
# # Add to Python path
# sys.path.insert(0, RAG_FOLDER_PATH)

# # Try to import your RAG code
# RAG_READY = False
# try:
#     # First, check if we can import the required modules
#     logger.info("Attempting to import from RAG folder...")
    
#     # Import your existing modules
#     from retrieval_pipeline import db, model
#     from langchain_openai import ChatOpenAI
#     from langchain_core.messages import SystemMessage, HumanMessage
    
#     logger.info("✅ Successfully imported RAG code!")
#     RAG_READY = True
    
# except ImportError as e:
#     logger.error(f"❌ Could not import RAG code: {e}")
#     logger.error("Please check that all dependencies are installed in your RAG folder's environment")
    
#     # List files in RAG folder to help debug
#     try:
#         files = os.listdir(RAG_FOLDER_PATH)
#         logger.info(f"Files in RAG folder: {files}")
#     except:
#         pass

# app = FastAPI(title="RAG Dashboard API")

# # Configure CORS
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# class QueryRequest(BaseModel):
#     query: str
#     k: Optional[int] = 5

# @app.get("/api/health")
# async def health_check():
#     return {
#         "status": "healthy",
#         "rag_ready": RAG_READY,
#         "rag_path": RAG_FOLDER_PATH,
#         "python_path": sys.path[:3]  # Show first few paths
#     }

# # @app.get("/api/analytics")
# # async def get_analytics():
# #     """Get analytics data """
# #       # Get REAL document count from your vector store
# #     try:
# #         if RAG_READY:
# #             collection_data = db.get()
# #             real_doc_count = len(collection_data['documents']) if collection_data['documents'] else 0
# #         else:
# #             real_doc_count = 100
# #     except:
# #         real_doc_count = 100

# #     # Get real source filenames from your vector store
# #     if RAG_READY:
# #         collection_data = db.get()
# #         metadatas = collection_data['metadatas']
    
# #     # Extract unique source filenames
# #         sources = set()
# #         for m in metadatas[:50]:  # Check first 50 docs
# #             if m and 'source' in m:
# #                 # Extract just the filename from the path
# #                 filename = os.path.basename(m['source'])
# #                 sources.add(filename)
        
# #         top_docs_names = list(sources)[:5] or ['tesla.txt', 'spacex.txt', 'microsoft.txt']
# #     else:
# #         top_docs_names = ['document1.txt', 'document2.txt', 'document3.txt']

# #     return {
# #         "total_queries": 1234,
# #         "total_documents": real_doc_count,
# #         "avg_response_time": 1.2,
# #         "accuracy": 94.2,
# #         "trend_labels": ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
# #         "query_trend": [65, 78, 92, 85, 110, 95, 120],
# #         "top_docs_names": top_docs_names,
# #         "top_docs_counts": [45, 38, 32],
# #         "response_distribution": [45, 30, 15, 10],
# #         "success_rates": [92, 94, 93, 96],
# #         "recent_queries": [
# #             {"query": "What is RAG?", "time": "2 min ago", "response_time": "1.2s", "docs_used": 3, "status": "success"},
# #             {"query": "How does ChromaDB work?", "time": "5 min ago", "response_time": "0.9s", "docs_used": 2, "status": "success"},
# #         ]
# #     }

# @app.get("/api/analytics")
# async def get_analytics():
#     response_distribution = [
#         {"name":"<1s","value":0},
#         {"name":"1-2s","value":0},
#         {"name":"2-3s","value":0},
#         {"name":">3s","value":0}
#     ]
#     try:
#         items = redis_client.lrange("query_history", 0, -1)
#         history = [json.loads(i) for i in items]
#         # Response time distribution
#         dist = {"<1s":0,"1-2s":0,"2-3s":0,">3s":0}

#         for h in history:
#             t = h.get("response_time",0)

#             if t < 1:
#                 dist["<1s"] += 1
#             elif t < 2:
#                 dist["1-2s"] += 1
#             elif t < 3:
#                 dist["2-3s"] += 1
#             else:
#                 dist[">3s"] += 1
#         response_distribution = [
#             {"name":"<1s","value":dist["<1s"]},
#             {"name":"1-2s","value":dist["1-2s"]},
#             {"name":"2-3s","value":dist["2-3s"]},
#             {"name":">3s","value":dist[">3s"]}
#         ]
#     except:
#         history = []

#     total_queries = len(history)

#     # response time
#     response_times = [h.get("response_time",0) for h in history if h.get("response_time")]
#     avg_response_time = round(statistics.mean(response_times),2) if response_times else 0

#     # query trend by weekday
#     days = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]
#     trend_map = {d:0 for d in days}

#     for h in history:
#         dt = datetime.fromisoformat(h["timestamp"])
#         day = dt.strftime("%a")
#         trend_map[day] += 1

#     trend_labels = list(trend_map.keys())
#     query_trend = list(trend_map.values())

#     # top documents
#     doc_counter = Counter()

#     for h in history:
#         for s in h.get("sources",[]):
#             filename = os.path.basename(s)
#             doc_counter[filename]+=1

#     top_docs = doc_counter.most_common(5)

#     top_docs_names = [d[0] for d in top_docs]
#     top_docs_counts = [d[1] for d in top_docs]

#     # vector db document count
#     try:
#         collection_data = db.get()
#         total_documents = len(collection_data['documents'])
#     except:
#         total_documents = 0

#     # recent queries
#     recent_queries = history[:5]

#     # return {
#     #     "total_queries": total_queries,
#     #     "total_documents": total_documents,
#     #     "avg_response_time": avg_response_time,
#     #     "accuracy": 0,
#     #     "trend_labels": trend_labels,
#     #     "query_trend": query_trend,
#     #     "top_docs_names": top_docs_names,
#     #     "top_docs_counts": top_docs_counts,
#     #     "recent_queries": recent_queries
#     # }
#     return {
#     "total_queries": total_queries,
#     "total_documents": total_documents,
#     "avg_response_time": avg_response_time,
#     "trend_labels": trend_labels,
#     "query_trend": query_trend,
#     "top_docs_names": top_docs_names,
#     "top_docs_counts": top_docs_counts,
#     "response_distribution": response_distribution,
#     "recent_queries": recent_queries
#     }

# # To retrieve query history, we will use Redis to store recent queries and their results. This allows us to have a simple in-memory store that can be easily accessed and displayed on the frontend.
# @app.get("/api/history")
# async def get_history(limit: int = 10):

#     try:
#         items = redis_client.lrange("query_history", 0, limit - 1)
#         # lrange returns a range of elements from a list stored at a specified key
#         history = [json.loads(i) for i in items]

#         return {"history": history}

#     except Exception as e:
#         return {"history": [], "error": "Redis not available"}


# # @app.post("/api/query")
# # async def query_rag(request: QueryRequest):
# #     """Query your RAG system"""
    
# #     if not RAG_READY:
# #         return {
# #             "answer": "⚠️ RAG system not available. Please check:\n1. Your RAG code is in the correct folder\n2. All dependencies are installed\n3. Your retrieval_pipeline.py works",
# #             "sources": [],
# #             "query": request.query
# #         }
    
# #     try:
# #         # Use your RAG code
# #         retriever = db.as_retriever(search_kwargs={"k": request.k})
# #         relevant_docs = retriever.invoke(request.query)
        
# #         # Format context
# #         combined_input = f"""Based on the following documents, please answer this question: {request.query}
# # Documents:
# # {chr(10).join([f"- {doc.page_content}" for doc in relevant_docs])}

# # Please provide a clear, helpful answer using only the information from these documents."""
        
# #         # Call your model
# #         messages = [
# #             SystemMessage(content="You are a helpful assistant."),
# #             HumanMessage(content=combined_input),
# #         ]
# #         result = model.invoke(messages)
        
# #         return {
# #             "answer": result.content,
# #             "sources": [
# #                 {
# #                     "content": doc.page_content[:300] + "...",
# #                     "source": doc.metadata.get("source", "unknown"),
# #                 }
# #                 for doc in relevant_docs
# #             ],
# #             "query": request.query
# #         }
        
# #     except Exception as e:
# #         logger.error(f"Error processing query: {e}")
# #         return {
# #             "answer": f"Error: {str(e)}",
# #             "sources": [],
# #             "query": request.query
# #         }

# @app.post("/api/query")
# async def query_rag(request: QueryRequest):
#     """Query your RAG system"""
    
#     if not RAG_READY:
#         return {
#             "answer": "⚠️ RAG system not available.",
#             "sources": [],
#             "query": request.query
#         }
    
#     try:
#         # Use your RAG code
#         retriever = db.as_retriever(search_kwargs={"k": request.k})
#         relevant_docs = retriever.invoke(request.query)
        
#         # If no documents found
#         if not relevant_docs:
#             # return {
#             #     "answer": "I don't have information about that in my documents.",
#             #     "sources": [],
#             #     "query": request.query
#             # }
#             results = db.similarity_search_with_score(request.query, k=request.k)

#             docs = [r[0] for r in results]
#             scores = [r[1] for r in results]

#             best_score = scores[0] if scores else 1


#             # GOOD RESULT
#             if best_score <= 0.6:
#                 relevant_docs = docs

#         # LOW SIMILARITY → fallback pipeline
#         else:
#             from retrieval_pipeline import understand_query_from_web, expand_query

#             # Step 1: understand query
#             web_context = understand_query_from_web(request.query)

#             # Step 2: expand query
#             improved_query = expand_query(request.query, web_context)

#             # Step 3: search DB again
#             new_results = db.similarity_search_with_score(improved_query, k=request.k)

#             new_docs = [r[0] for r in new_results]
#             new_scores = [r[1] for r in new_results]

#             new_best_score = new_scores[0] if new_scores else 1

#             if new_best_score <= 0.6:
#                 relevant_docs = new_docs
#             else:
#                 # Still not found
# #                 return {
# #                     "answer": f"""I could not find relevant information in your documents.

# # However, here is what your query means based on web search:

# # {web_context}

# # But this topic does not exist in your uploaded documents.""",
# #             "sources": [],
# #             "query": request.query
# #         }
#                 return {
#     "answer": "I could not find relevant information in your documents. This topic does not exist in your uploaded documents.",
#     "sources": [],
#     "query": request.query
# }
        
#         # Format context - STRICT VERSION
#         combined_input = f"""You are a precise question-answering system. Follow these rules STRICTLY:

# 1. ONLY use information from the provided documents below
# 2. If the documents don't contain the answer, say EXACTLY: "I don't have information about that in my documents."
# 3. Do NOT make up information
# 4. Do NOT talk about related topics if the exact answer isn't found
# 5. Do NOT mention what's NOT in the documents

# Documents:
# {chr(10).join([f"- {doc.page_content}" for doc in relevant_docs])}

# Question: {request.query}

# Answer:"""

# #         combined_input = f"""
# # Documents:
# # {chr(10).join([f"- {doc.page_content}" for doc in relevant_docs])}

# # Question: { request.query}

# # Answer based ONLY on these documents.
# # """
        
#         # Call your model
#         messages = [
#             SystemMessage(content="You are a precise assistant. Only answer from documents."),
#             HumanMessage(content=combined_input),
#         ]
#         # Start the timer right before invoking the model to get accurate response time for analytics
#         start_time = datetime.now()
#         result = model.invoke(messages)
#         # Start and end time to calculate response time for analytics in dashboard
#         # run rag
#         end_time = datetime.now()
#         response_time = (end_time - start_time).total_seconds()

#         # Save query history in Redis
#         history_item = {
#             "query": request.query,
#             "answer": result.content,
#             "timestamp": datetime.now().isoformat(),
#             "docs_used": len(relevant_docs),
#             "response_time": response_time,
#             "status": "success",
#             "sources": [doc.metadata.get("source","unknown") for doc in relevant_docs]
#         }

#         redis_client.lpush("query_history", json.dumps(history_item))

#         # keep only last 10 queries
#         redis_client.ltrim("query_history", 0, 9)

#         # expire after 24 hours
#         # redis_client.expire("query_history", 86400)
#         # redis_client.expire("query_history", 60)
#         # set expiry only if not already set
#         if redis_client.ttl("query_history") == -1:
#             redis_client.expire("query_history", 3600)
        
#         return {
#             "answer": result.content,
#             "sources": [
#                 {
#                     "content": doc.page_content[:300] + "...",
#                     "source": doc.metadata.get("source", "unknown"),
#                 }
#                 for doc in relevant_docs
#             ],
#             "query": request.query
#         }
        
#     except Exception as e:
#         logger.error(f"Error processing query: {e}")
#         return {
#             "answer": f"Error processing query",
#             "sources": [],
#             "query": request.query
#         }


# if __name__ == "__main__":
#     uvicorn.run(app, host="127.0.0.1", port=8000)
































# backend/app.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import sys
import os
from typing import Optional, Dict, Any
import logging
from collections import Counter
from datetime import datetime
import statistics
import redis
import json

# ---------------- LOGGING ---------------- #

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---------------- RAG PATH ---------------- #

RAG_FOLDER_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
logger.info(f"Looking for RAG code at: {RAG_FOLDER_PATH}")

# ---------------- REDIS ---------------- #

redis_client = redis.Redis(
    host="localhost",
    port=6379,
    decode_responses=True
)

# ---------------- PYTHON PATH ---------------- #

sys.path.insert(0, RAG_FOLDER_PATH)

# ---------------- IMPORT RAG ---------------- #

RAG_READY = False

try:

    from retrieval_pipeline import db, model
    from langchain_openai import ChatOpenAI
    from langchain_core.messages import SystemMessage, HumanMessage

    logger.info("✅ Successfully imported RAG code!")
    RAG_READY = True

except ImportError as e:
    logger.error(f"❌ Could not import RAG code: {e}")

# ---------------- FASTAPI ---------------- #

app = FastAPI(title="RAG Dashboard API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------- REQUEST MODEL ---------------- #

class QueryRequest(BaseModel):
    query: str
    k: Optional[int] = 5


# =====================================================
# GRAPH AGENT SECTION
# =====================================================

graph_llm = model


def extract_graph_data(answer: str, docs) -> Dict[str, Any]:
    """
    STEP 1
    Extract structured numeric data from answer + documents
    """

    context = "\n".join([d.page_content for d in docs])

    prompt = f"""
You are a data extraction system.

Your job is to detect if the answer contains numerical data that can be visualized.

If yes, extract labels and values.

Rules:
- Only return JSON
- If no data exists return: {{"chart": false}}

Context:
{context}

Answer:
{answer}

Examples:

Bar chart:
{{"chart": true, "labels": ["A","B","C"], "values":[10,20,30]}}

Line chart:
{{"chart": true, "labels": ["2019","2020","2021"], "values":[100,150,200]}}
"""

    messages = [
        SystemMessage(content="You extract chart data."),
        HumanMessage(content=prompt),
    ]

    # result = graph_llm.invoke(messages)

    # try:
    #     return json.loads(result.content)
    # except:
    #     return {"chart": False}
    result = graph_llm.invoke(messages)

    try:
        content = result.content.strip()

        # Remove markdown code blocks like ```json ... ```
        import re
        content = re.sub(r"```json|```", "", content).strip()

        return json.loads(content)

    except Exception as e:
        logger.warning(f"Graph extraction failed: {e}")
        return {"chart": False}


def recommend_chart(data_json: Dict[str, Any]) -> Dict[str, Any]:
    """
    STEP 2
    Recommend best chart type
    """

    prompt = f"""
You are a visualization expert.

Choose the best chart type.

Rules:
- Bar → categorical comparison
- Line → time series
- Pie → percentage distribution
- Table → if visualization is not useful

Dataset:
{json.dumps(data_json)}

Return JSON only:

{{"chart_type":"bar"}}
"""

    messages = [
        SystemMessage(content="Recommend chart type."),
        HumanMessage(content=prompt),
    ]

    result = graph_llm.invoke(messages)

    try:
        chart_meta = json.loads(result.content)
        data_json["chart_type"] = chart_meta.get("chart_type", "bar")
    except:
        data_json["chart_type"] = "bar"

    # return data_json
    labels = data_json.get("labels", [])
    values = data_json.get("values", [])

    data = []
    for i in range(len(labels)):
        data.append({
            "label": labels[i],
            "value": values[i] if i < len(values) else 0
        })

    graph = {
        "type": data_json.get("chart_type", "bar"),
        "data": data,
        "x_key": "label",
        "y_key": "value",
        "x_label": "Category",
        "y_label": "Value"
    }

    return graph


# =====================================================
# HEALTH CHECK
# =====================================================

@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "rag_ready": RAG_READY,
        "rag_path": RAG_FOLDER_PATH,
        "python_path": sys.path[:3]
    }


# =====================================================
# ANALYTICS
# =====================================================

@app.get("/api/analytics")
async def get_analytics():

    try:
        items = redis_client.lrange("query_history", 0, -1)
        history = [json.loads(i) for i in items]
    except:
        history = []

    total_queries = len(history)

    response_times = [h.get("response_time",0) for h in history if h.get("response_time")]
    avg_response_time = round(statistics.mean(response_times),2) if response_times else 0

    days = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]
    trend_map = {d:0 for d in days}

    for h in history:
        dt = datetime.fromisoformat(h["timestamp"])
        day = dt.strftime("%a")
        trend_map[day]+=1

    trend_labels = list(trend_map.keys())
    query_trend = list(trend_map.values())

    doc_counter = Counter()

    for h in history:
        for s in h.get("sources",[]):
            filename = os.path.basename(s)
            doc_counter[filename]+=1

    top_docs = doc_counter.most_common(5)

    top_docs_names = [d[0] for d in top_docs]
    top_docs_counts = [d[1] for d in top_docs]

    try:
        collection_data = db.get()
        total_documents = len(collection_data['documents'])
    except:
        total_documents = 0

    recent_queries = history[:5]

    return {
        "total_queries": total_queries,
        "total_documents": total_documents,
        "avg_response_time": avg_response_time,
        "trend_labels": trend_labels,
        "query_trend": query_trend,
        "top_docs_names": top_docs_names,
        "top_docs_counts": top_docs_counts,
        "recent_queries": recent_queries
    }


# =====================================================
# QUERY HISTORY
# =====================================================

@app.get("/api/history")
async def get_history(limit: int = 10):

    try:
        items = redis_client.lrange("query_history", 0, limit - 1)
        history = [json.loads(i) for i in items]
        return {"history": history}
    except:
        return {"history": []}


# =====================================================
# MAIN QUERY ENDPOINT
# =====================================================

@app.post("/api/query")
async def query_rag(request: QueryRequest):

    if not RAG_READY:
        return {
            "answer": "⚠️ RAG system not available.",
            "sources": [],
            "query": request.query
        }

    try:

        retriever = db.as_retriever(search_kwargs={"k": request.k})
        relevant_docs = retriever.invoke(request.query)

        if not relevant_docs:
            return {
                "answer": "I don't have information about that in my documents.",
                "sources": [],
                "query": request.query
            }

        combined_input = f"""
You are a precise QA system.

Use ONLY the documents below.

Documents:
{chr(10).join([f"- {doc.page_content}" for doc in relevant_docs])}

Question: {request.query}

Answer:
"""

        messages = [
            SystemMessage(content="Answer only from documents."),
            HumanMessage(content=combined_input),
        ]

        start_time = datetime.now()

        result = model.invoke(messages)

        end_time = datetime.now()
        response_time = (end_time-start_time).total_seconds()

        # =====================================================
        # GRAPH AGENT
        # =====================================================

        # graph_data = {"chart": False}
        graph_data = {
            "type": None,
            "data": []
        }

        try:

            extracted = extract_graph_data(result.content, relevant_docs)

            if extracted.get("chart"):
                graph_data = recommend_chart(extracted)

        except Exception as e:
            logger.warning(f"Graph agent failed: {e}")

        # =====================================================
        # REDIS HISTORY
        # =====================================================

        history_item = {
            "query": request.query,
            "answer": result.content,
            "timestamp": datetime.now().isoformat(),
            "docs_used": len(relevant_docs),
            "response_time": response_time,
            "status": "success",
            "sources": [doc.metadata.get("source","unknown") for doc in relevant_docs]
        }

        redis_client.lpush("query_history", json.dumps(history_item))
        redis_client.ltrim("query_history",0,9)

        if redis_client.ttl("query_history") == -1:
            redis_client.expire("query_history",3600)
        logger.info(f"GRAPH DATA: {graph_data}")
        return {
            "answer": result.content,
            "graph": graph_data,
            "sources": [
                {
                    "content": doc.page_content[:300] + "...",
                    "source": doc.metadata.get("source","unknown"),
                }
                for doc in relevant_docs
            ],
            "query": request.query
        }

    except Exception as e:

        logger.error(f"Error processing query: {e}")

        return {
            "answer": "Error processing query",
            "sources": [],
            "query": request.query
        }


# =====================================================
# RUN SERVER
# =====================================================

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)





































# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from pydantic import BaseModel
# import uvicorn
# import sys
# import os
# import logging
# import redis
# import json
# import statistics

# from typing import Optional
# from collections import Counter
# from datetime import datetime

# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger(__name__)

# # Path to RAG project
# RAG_FOLDER_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
# sys.path.insert(0, RAG_FOLDER_PATH)

# # Redis
# redis_client = redis.Redis(host="localhost", port=6379, decode_responses=True)

# # Import RAG
# RAG_READY = False
# try:
#     from retrieval_pipeline import db, model
#     from langchain_core.messages import SystemMessage, HumanMessage
#     RAG_READY = True
#     logger.info("✅ RAG loaded successfully")
# except ImportError as e:
#     logger.error(f"❌ RAG import error: {e}")

# app = FastAPI(title="RAG Dashboard API")

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:5173", "http://localhost:3000"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )


# class QueryRequest(BaseModel):
#     query: str
#     k: Optional[int] = 5


# # -------------------------
# # HEALTH
# # -------------------------

# @app.get("/api/health")
# async def health_check():
#     return {"status": "healthy", "rag_ready": RAG_READY}


# # -------------------------
# # ANALYTICS
# # -------------------------

# @app.get("/api/analytics")
# async def get_analytics():

#     try:
#         items = redis_client.lrange("query_history", 0, -1)
#         history = [json.loads(i) for i in items]
#     except:
#         history = []

#     total_queries = len(history)

#     response_times = [h.get("response_time", 0) for h in history]
#     avg_response_time = round(statistics.mean(response_times), 2) if response_times else 0

#     # Response time distribution
#     dist = {"<1s": 0, "1-2s": 0, "2-3s": 0, ">3s": 0}

#     for h in history:
#         t = h.get("response_time", 0)

#         if t < 1:
#             dist["<1s"] += 1
#         elif t < 2:
#             dist["1-2s"] += 1
#         elif t < 3:
#             dist["2-3s"] += 1
#         else:
#             dist[">3s"] += 1

#     response_distribution = [
#         {"name": k, "value": v} for k, v in dist.items()
#     ]

#     # Query trend
#     days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
#     trend_map = {d: 0 for d in days}

#     for h in history:
#         dt = datetime.fromisoformat(h["timestamp"])
#         day = dt.strftime("%a")
#         trend_map[day] += 1

#     trend_labels = list(trend_map.keys())
#     query_trend = list(trend_map.values())

#     # Top docs
#     doc_counter = Counter()

#     for h in history:
#         for s in h.get("sources", []):
#             filename = os.path.basename(s)
#             doc_counter[filename] += 1

#     top_docs = doc_counter.most_common(5)

#     top_docs_names = [d[0] for d in top_docs]
#     top_docs_counts = [d[1] for d in top_docs]

#     try:
#         collection_data = db.get()
#         total_documents = len(collection_data["documents"])
#     except:
#         total_documents = 0

#     recent_queries = history[:5]

#     return {
#         "total_queries": total_queries,
#         "total_documents": total_documents,
#         "avg_response_time": avg_response_time,
#         "trend_labels": trend_labels,
#         "query_trend": query_trend,
#         "top_docs_names": top_docs_names,
#         "top_docs_counts": top_docs_counts,
#         "response_distribution": response_distribution,
#         "recent_queries": recent_queries
#     }


# # -------------------------
# # QUERY HISTORY
# # -------------------------

# @app.get("/api/history")
# async def get_history(limit: int = 10):

#     try:
#         items = redis_client.lrange("query_history", 0, limit - 1)
#         history = [json.loads(i) for i in items]
#         return {"history": history}

#     except:
#         return {"history": []}


# # -------------------------
# # GRAPH AGENTS
# # -------------------------

# # def extract_chart_data(query, docs):

# #     prompt = f"""
# # Extract structured numerical data for charts.

# # Return JSON:

# # {{
# #  "data":[{{"x":"label","y":number}}]
# # }}

# # Question:
# # {query}

# # Documents:
# # {docs}
# # """

# #     res = model.invoke([HumanMessage(content=prompt)])

# #     try:
# #         return json.loads(res.content)
# #     except:
# #         return {"data": []}

# def extract_chart_data(query, docs):
#     """
#     Extract structured numerical data for charts with better prompting
#     """
    
#     prompt = f"""
# You are a data extraction expert. Analyze the query and documents to extract numerical data suitable for visualization.

# Query: "{query}"

# Documents:
# {docs}

# Task:
# 1. Identify numerical data points relevant to the query
# 2. Extract them in a structured format for charting
# 3. For comparison queries (like "compare X and Y"), create paired data points

# Return a JSON object with this exact structure:
# {{
#   "data": [
#     {{"category": "Africa", "value": 22148, "region": "Sub-Saharan Africa"}},
#     {{"category": "Middle East", "value": 7454, "region": "Middle East and North Africa"}}
#   ],
#   "title": "Baby Food Units Sold: Africa vs Middle East",
#   "x_label": "Region",
#   "y_label": "Units Sold",
#   "description": "Comparison of baby food unit sales across regions"
# }}

# Guidelines:
# - Extract ALL numerical values mentioned in the documents
# - Group data by categories mentioned in the query
# - Use meaningful keys: "category", "value", "region", "country", etc.
# - If you find sales figures, units, percentages, or counts - extract them
# - If no numerical data is found, return {{"data": []}} but first try to infer from context

# IMPORTANT: Return ONLY the JSON, no other text.
# """

#     try:
#         res = model.invoke([HumanMessage(content=prompt)])
        
#         # Try to parse the response
#         content = res.content
        
#         # Clean the response - remove markdown code blocks if present
#         if '```json' in content:
#             content = content.split('```json')[1].split('```')[0].strip()
#         elif '```' in content:
#             content = content.split('```')[1].split('```')[0].strip()
        
#         chart_data = json.loads(content)
        
#         # Validate structure
#         if "data" not in chart_data:
#             chart_data = {"data": chart_data}  # Try to wrap if it's just an array
        
#         return chart_data
        
#     except json.JSONDecodeError as e:
#         logger.error(f"JSON parse error: {e}")
#         logger.error(f"Raw response: {res.content}")
        
#         # Fallback: Try to extract data manually
#         return manual_data_extraction(query, docs)
#     except Exception as e:
#         logger.error(f"Chart extraction error: {e}")
#         return {"data": []}

# def manual_data_extraction(query, docs):
#     """
#     Fallback function to manually extract numbers from text
#     """
#     import re
    
#     # Find all numbers in the text
#     numbers = re.findall(r'\b\d{3,5}\b', docs)  # Find 3-5 digit numbers
    
#     if numbers:
#         # Try to create simple data points
#         data = []
#         categories = ["Africa", "Middle East", "Region 1", "Region 2"]
        
#         for i, num in enumerate(numbers[:4]):  # Limit to 4 points
#             data.append({
#                 "category": categories[i % len(categories)],
#                 "value": int(num)
#             })
        
#         return {
#             "data": data,
#             "title": "Extracted Data Points",
#             "x_label": "Category",
#             "y_label": "Value"
#         }
    
#     return {"data": []}

# def aggregate_chart_data(chart_data):
#     """Aggregate duplicate entries by summing values"""
#     if not chart_data or "data" not in chart_data:
#         return chart_data
    
#     data = chart_data["data"]
#     if not data:
#         return chart_data
    
#     # Find the category key and value key
#     sample = data[0]
#     category_key = None
#     value_key = None
    
#     # Try to identify category and value fields
#     for key in ["category", "country", "region", "name"]:
#         if key in sample:
#             category_key = key
#             break
    
#     for key in ["value", "units_sold", "sales", "count"]:
#         if key in sample:
#             value_key = key
#             break
    
#     if not category_key or not value_key:
#         return chart_data
    
#     # Aggregate
#     aggregated = {}
#     for item in data:
#         category = item[category_key]
#         value = item[value_key]
        
#         if category not in aggregated:
#             # Keep all other fields from first occurrence
#             aggregated[category] = item.copy()
#         else:
#             # Sum the value
#             aggregated[category][value_key] += value
    
#     # Convert back to list
#     chart_data["data"] = list(aggregated.values())
    
#     return chart_data

# # def recommend_chart(data):

# #     prompt = f"""
# # Choose best chart type.

# # Allowed: bar, line, pie, area

# # Dataset:
# # {json.dumps(data)}

# # Return JSON:

# # {{
# # "type":"bar",
# # "x_key":"x",
# # "y_key":"y"
# # }}
# # """

# #     res = model.invoke([HumanMessage(content=prompt)])

# #     try:
# #         return json.loads(res.content)
# #     except:
# #         return {"type": "bar", "x_key": "x", "y_key": "y"}

# # def recommend_chart(data):
# #     """
# #     Choose the best chart type based on data structure
# #     """
    
# #     # If data is a string, parse it
# #     if isinstance(data, str):
# #         try:
# #             data = json.loads(data)
# #         except:
# #             data = {"data": []}
    
# #     # Get the actual data array
# #     chart_data = data.get("data", []) if isinstance(data, dict) else data
    
# #     if not chart_data:
# #         return {"type": "bar", "x_key": "category", "y_key": "value"}
    
# #     # Analyze data to determine best chart type
# #     num_points = len(chart_data)
    
# #     # Check if data has time/date component
# #     has_date = any(key in chart_data[0] for key in ["date", "month", "year", "day", "time"])
    
# #     # Check if data is for comparison
# #     is_comparison = num_points <= 10 and not has_date
    
# #     # Determine chart type
# #     if num_points <= 5 and is_comparison:
# #         chart_type = "pie" if num_points <= 4 else "bar"
# #     elif has_date or num_points > 10:
# #         chart_type = "line"
# #     else:
# #         chart_type = "bar"
    
# #     # Find appropriate keys
# #     sample = chart_data[0]
# #     keys = list(sample.keys())
    
# #     # Find x_key (categorical/identifier)
# #     x_key = None
# #     for key in ["category", "region", "country", "name", "label", "date"]:
# #         if key in sample:
# #             x_key = key
# #             break
    
# #     if not x_key:
# #         x_key = keys[0] if keys else "x"
    
# #     # Find y_key (numerical value)
# #     y_key = None
# #     for key in ["value", "sales", "units", "count", "total", "amount"]:
# #         if key in sample:
# #             y_key = key
# #             break
    
# #     if not y_key:
# #         # Find any numerical key
# #         for key in keys:
# #             if isinstance(sample[key], (int, float)):
# #                 y_key = key
# #                 break
# #         if not y_key and len(keys) > 1:
# #             y_key = keys[1]
# #         else:
# #             y_key = "y"
    
# #     return {
# #         "type": chart_type,
# #         "x_key": x_key,
# #         "y_key": y_key
# #     }

# def recommend_chart(data):
#     """
#     Choose the best chart type based on data structure and characteristics
#     """
    
#     # If data is a string, parse it
#     if isinstance(data, str):
#         try:
#             data = json.loads(data)
#         except:
#             data = {"data": []}
    
#     # Get the actual data array
#     chart_data = data.get("data", []) if isinstance(data, dict) else data
    
#     if not chart_data:
#         return {"type": "bar", "x_key": "category", "y_key": "value"}
    
#     # Analyze data to determine best chart type
#     num_points = len(chart_data)
    
#     # Check if data has time/date component
#     has_date = any(key in chart_data[0] for key in ["date", "month", "year", "day", "time"])
    
#     # Check if values are percentages that sum to ~100
#     values = [item.get("value", 0) or item.get("units_sold", 0) or item.get("y", 0) for item in chart_data]
#     total = sum(values)
#     is_percentage = abs(total - 100) < 0.1 or any(v <= 1 for v in values)  # If values are small or sum to 100
    
#     # Check if it's a comparison across categories
#     is_comparison = num_points <= 8 and not has_date
    
#     # Determine chart type with better logic
#     if has_date:
#         chart_type = "line"  # Time series data
#     elif is_percentage and num_points <= 5:
#         chart_type = "pie"  # Percentage breakdown with few categories
#     elif is_comparison and num_points > 3:
#         chart_type = "bar"  # Bar charts are better for comparing multiple items
#     elif num_points > 8:
#         chart_type = "line" if not is_comparison else "bar"
#     else:
#         chart_type = "bar"  # Default to bar
    
#     # Find appropriate keys
#     sample = chart_data[0]
#     keys = list(sample.keys())
    
#     # Find x_key (categorical/identifier)
#     x_key = None
#     for key in ["country", "region", "category", "name", "label"]:
#         if key in sample:
#             x_key = key
#             break
    
#     if not x_key:
#         x_key = keys[0] if keys else "category"
    
#     # Find y_key (numerical value)
#     y_key = None
#     for key in ["units_sold", "value", "sales", "count", "total"]:
#         if key in sample:
#             y_key = key
#             break
    
#     if not y_key:
#         # Find any numerical key
#         for key in keys:
#             if isinstance(sample[key], (int, float)):
#                 y_key = key
#                 break
#         if not y_key and len(keys) > 1:
#             y_key = keys[1]
#         else:
#             y_key = "value"
    
#     return {
#         "type": chart_type,
#         "x_key": x_key,
#         "y_key": y_key
#     }

# #  -------------------------
# # MAIN RAG QUERY
# # -------------------------
# @app.post("/api/query")
# async def query_rag(request: QueryRequest):

#     logger.info(f"Incoming query: {request.query}")

#     if not RAG_READY:
#         logger.warning("RAG system not ready")
#         return {
#             "answer": "⚠️ RAG system not available.",
#             "sources": [],
#             "query": request.query
#         }

#     try:

#         # -------- Retrieval --------
#         retriever = db.as_retriever(search_kwargs={"k": request.k})
#         relevant_docs = retriever.invoke(request.query)

#         logger.info(f"Retriever returned {len(relevant_docs)} documents")

#         if not relevant_docs:

#             logger.info("Retriever empty → running similarity search")

#             results = db.similarity_search_with_score(request.query, k=request.k)

#             docs = [r[0] for r in results]
#             scores = [r[1] for r in results]

#             best_score = scores[0] if scores else 1

#             logger.info(f"Best similarity score: {best_score}")

#             if best_score <= 0.6:
#                 relevant_docs = docs
#                 logger.info(f"Using {len(relevant_docs)} docs from similarity search")
#             else:
#                 logger.warning("No relevant documents found")

#                 return {
#                     "answer": "I could not find relevant information in your documents.",
#                     "sources": [],
#                     "query": request.query,
#                     "graph": None
#                 }

#         docs_text = "\n".join([doc.page_content for doc in relevant_docs])

#         logger.info(f"Total document text length: {len(docs_text)}")

#         # -------- Answer Generation --------

#         combined_input = f"""
# Answer strictly using these documents.

# Documents:
# {docs_text}

# Question:
# {request.query}

# Answer:
# """

#         messages = [
#             SystemMessage(content="Answer only from provided documents."),
#             HumanMessage(content=combined_input),
#         ]

#         start_time = datetime.now()

#         result = model.invoke(messages)

#         end_time = datetime.now()

#         response_time = (end_time - start_time).total_seconds()

#         logger.info(f"Model response generated in {response_time}s")

#         # -------- GRAPH PIPELINE --------
#         # graph = None

#         # try:
#         #     logger.info("Starting graph extraction")
            
#         #     # Get chart data
#         #     chart_data = extract_chart_data(request.query, docs_text)
            
#         #     logger.info(f"Chart data returned: {json.dumps(chart_data, indent=2)}")
            
#         #     if chart_data and chart_data.get("data") and len(chart_data["data"]) > 0:
                
#         #         logger.info(f"Chart data points: {len(chart_data['data'])}")
                
#         #         # Use the enhanced recommend_chart function
#         #         chart_meta = recommend_chart(chart_data)
                
#         #         logger.info(f"Chart recommendation: {chart_meta}")
                
#         #         # Determine the best keys to use for x and y axes
#         #         data_sample = chart_data["data"][0] if chart_data["data"] else {}
                
#         #         # Smart key selection
#         #         possible_x_keys = ["category", "region", "country", "name", "label", "date", "month", "year", "day"]
#         #         possible_y_keys = ["value", "sales", "units", "count", "total", "amount", "number", "percentage"]
                
#         #         x_key = chart_meta.get("x_key")
#         #         y_key = chart_meta.get("y_key")
                
#         #         # If the recommended keys don't exist in the data, find appropriate ones
#         #         if x_key not in data_sample:
#         #             for key in possible_x_keys:
#         #                 if key in data_sample:
#         #                     x_key = key
#         #                     break
#         #             else:
#         #                 # Fallback to first key
#         #                 x_key = list(data_sample.keys())[0] if data_sample else "category"
                
#         #         if y_key not in data_sample:
#         #             for key in possible_y_keys:
#         #                 if key in data_sample:
#         #                     y_key = key
#         #                     break
#         #             else:
#         #                 # Fallback to second key or "value"
#         #                 keys = list(data_sample.keys())
#         #                 y_key = keys[1] if len(keys) > 1 else "value"
                
#         #         # Build complete graph object
#         #         graph = {
#         #             "type": chart_meta.get("type", "bar"),
#         #             "x_key": x_key,
#         #             "y_key": y_key,
#         #             "data": chart_data.get("data", []),
#         #             "title": chart_data.get("title", f"Data Visualization: {request.query[:50]}..."),
#         #             "x_label": chart_data.get("x_label", x_key),
#         #             "y_label": chart_data.get("y_label", y_key),
#         #             "description": chart_data.get("description", f"Visualization of {request.query}")
#         #         }
                
#         #         logger.info(f"Graph successfully created: {graph['type']} with {len(graph['data'])} points")
                
#         graph = None

#         try:
#             logger.info("Starting graph extraction")
            
#             # Get chart data
#             chart_data = extract_chart_data(request.query, docs_text)
            
#             logger.info(f"Raw chart data: {json.dumps(chart_data, indent=2)}")
            
#             if chart_data and chart_data.get("data") and len(chart_data["data"]) > 0:
                
#                 # Aggregate duplicate entries
#                 chart_data = aggregate_chart_data(chart_data)
                
#                 logger.info(f"Aggregated chart data: {len(chart_data['data'])} points")
                
#                 # Get chart recommendation
#                 chart_meta = recommend_chart(chart_data)
                
#                 logger.info(f"Chart recommendation: {chart_meta}")
                
#                 # Determine the best keys to use for x and y axes
#                 data_sample = chart_data["data"][0] if chart_data["data"] else {}
                
#                 # Smart key selection with fallbacks
#                 x_key = chart_meta.get("x_key")
#                 y_key = chart_meta.get("y_key")
                
#                 # If the recommended keys don't exist, find appropriate ones
#                 if x_key not in data_sample:
#                     for key in ["country", "region", "category", "name"]:
#                         if key in data_sample:
#                             x_key = key
#                             break
#                     else:
#                         x_key = list(data_sample.keys())[0] if data_sample else "category"
                
#                 if y_key not in data_sample:
#                     for key in ["units_sold", "value", "sales", "count"]:
#                         if key in data_sample:
#                             y_key = key
#                             break
#                     else:
#                         # Find first numerical key
#                         for key, val in data_sample.items():
#                             if isinstance(val, (int, float)):
#                                 y_key = key
#                                 break
#                         if not y_key:
#                             y_key = "value"
                
#                 # Build complete graph object
#                 graph = {
#                     "type": chart_meta.get("type", "bar"),
#                     "x_key": x_key,
#                     "y_key": y_key,
#                     "data": chart_data.get("data", []),
#                     "title": chart_data.get("title", f"Data Visualization: {request.query[:50]}..."),
#                     "x_label": chart_data.get("x_label", x_key),
#                     "y_label": chart_data.get("y_label", y_key or "Units Sold"),
#                     "description": chart_data.get("description", f"Visualization of {request.query}")
#                 }
                
#                 logger.info(f"Graph successfully created: {graph['type']} with {len(graph['data'])} points")
                
#             else:
#                 # Try to extract data from the answer as fallback
#                 logger.warning("No structured data found, trying to extract from answer")
                
#                 answer_text = result.content
                
#                 extract_from_answer_prompt = f"""
#         From this answer, extract numerical data points for visualization:

#         Answer:
#         {answer_text}

#         Original query: {request.query}

#         Extract any numbers, figures, or comparative data that could be visualized.
#         Return a JSON with this structure:
#         {{
#         "data": [
#             {{"category": "Item 1", "value": 123}},
#             {{"category": "Item 2", "value": 456}}
#         ],
#         "title": "Chart Title",
#         "x_label": "Category",
#         "y_label": "Value"
#         }}

#         If no numerical data found, return {{"data": []}}
#         """
                
#                 extract_res = model.invoke([HumanMessage(content=extract_from_answer_prompt)])
                
#                 try:
#                     content = extract_res.content
#                     if '```json' in content:
#                         content = content.split('```json')[1].split('```')[0].strip()
#                     elif '```' in content:
#                         content = content.split('```')[1].split('```')[0].strip()
                    
#                     answer_data = json.loads(content)
                    
#                     if answer_data.get("data") and len(answer_data["data"]) > 0:
#                         # Get chart recommendation for this data
#                         chart_meta = recommend_chart(answer_data)
                        
#                         graph = {
#                             "type": chart_meta.get("type", "bar"),
#                             "x_key": chart_meta.get("x_key", "category"),
#                             "y_key": chart_meta.get("y_key", "value"),
#                             "data": answer_data["data"],
#                             "title": answer_data.get("title", "Extracted from Answer"),
#                             "x_label": answer_data.get("x_label", "Category"),
#                             "y_label": answer_data.get("y_label", "Value"),
#                             "description": "Data extracted from the answer"
#                         }
#                         logger.info("Successfully extracted data from answer")
#                     else:
#                         logger.warning("Could not extract data from answer")
                        
#                 except Exception as e:
#                     logger.error(f"Failed to extract from answer: {e}")
                    
#         except Exception as graph_error:
#             logger.error(f"Graph pipeline failed: {graph_error}", exc_info=True)

#         # -------- Save Query History --------

#         try:

#             history_item = {
#                 "query": request.query,
#                 "answer": result.content,
#                 "graph": graph,
#                 "timestamp": datetime.now().isoformat(),
#                 "docs_used": len(relevant_docs),
#                 "response_time": response_time,
#                 "sources": [doc.metadata.get("source", "unknown") for doc in relevant_docs]
#             }

#             redis_client.lpush("query_history", json.dumps(history_item))
#             redis_client.ltrim("query_history", 0, 9)

#             if redis_client.ttl("query_history") == -1:
#                 redis_client.expire("query_history", 3600)

#             logger.info("Query saved to Redis history")

#         except Exception as redis_error:

#             logger.warning(f"Redis error: {redis_error}")

#         # -------- Response --------

#         logger.info(f"Returning response. Graph present: {graph is not None}")

#         return {
#             "answer": result.content,
#             "graph": graph,
#             "sources": [
#                 {
#                     "content": doc.page_content[:300] + "...",
#                     "source": doc.metadata.get("source", "unknown"),
#                 }
#                 for doc in relevant_docs
#             ],
#             "query": request.query
#         }

#     except Exception as e:

#         logger.error(f"Query error: {e}")

#         return {
#             "answer": "Error processing query",
#             "sources": [],
#             "query": request.query,
#             "graph": None
#         }
# # -------------------------
# # RUN SERVER
# # -------------------------

# if __name__ == "__main__":
#     uvicorn.run(app, host="127.0.0.1", port=8000)


