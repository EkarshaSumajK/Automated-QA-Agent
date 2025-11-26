from lib.vector_db import query_similar

async def retrieve_relevant_docs(query: str, top_k: int = 5):
    """Retrieve relevant documents using RAG"""
    documents = await query_similar(query, top_k)
    
    # Ensure metadata has filename property
    formatted_documents = []
    for doc in documents:
        formatted_documents.append({
            "text": doc["text"],
            "metadata": {
                "filename": doc.get("metadata", {}).get("filename", "unknown")
            },
            "distance": doc.get("distance", 0)
        })
    
    return {
        "documents": formatted_documents,
        "query": query
    }

def format_rag_context(context: dict) -> str:
    """Format RAG context for prompt"""
    formatted = f"Query: {context['query']}\n\nRelevant Documents:\n\n"
    
    for idx, doc in enumerate(context["documents"]):
        formatted += f"[{idx + 1}] Source: {doc['metadata']['filename']}\n"
        formatted += f"Content: {doc['text']}\n\n"
    
    return formatted

