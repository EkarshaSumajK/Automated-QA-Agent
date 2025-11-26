from sentence_transformers import SentenceTransformer
import os
import asyncio

model = None

def get_model():
    global model
    if model is None:
        model = SentenceTransformer('all-MiniLM-L6-v2')
    return model

async def generate_embedding(text: str):
    """Generate embedding for text"""
    transformer = get_model()
    # Run encoding in thread pool to avoid blocking
    loop = asyncio.get_event_loop()
    embedding = await loop.run_in_executor(
        None,
        lambda: transformer.encode(text, normalize_embeddings=True)
    )
    return embedding.tolist()

