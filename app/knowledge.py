from functools import lru_cache
from pinecone import Pinecone
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from app.config import settings


EMBEDDING_DIMENSION = 1024


@lru_cache()
def clients():
    if not settings.google_api_key or not settings.pinecone_api_key:
        raise ValueError("Google or Pinecone API key is missing.")

    embeddings = GoogleGenerativeAIEmbeddings(
        model=settings.google_embed_model,
        google_api_key=settings.google_api_key,
        output_dimensionality=EMBEDDING_DIMENSION
    )

    pc = Pinecone(
        api_key=settings.pinecone_api_key
    )

    return embeddings, pc


def ensure_index():
    _, pc = clients()

    print("Connecting to Pinecone:", settings.pinecone_index)

    index = pc.Index(settings.pinecone_index)

    return index


def embed(texts):
    embeddings, _ = clients()

    return embeddings.embed_documents(texts)


def search_kb(query, top_k=5):
    index = ensure_index()

    embeddings, _ = clients()

    vector = embeddings.embed_query(query)

    print("Embedding dimension:", len(vector))

    if len(vector) != EMBEDDING_DIMENSION:
        raise ValueError(
            f"Expected {EMBEDDING_DIMENSION} dimensions, "
            f"but received {len(vector)}"
        )

    result = index.query(
        vector=vector,
        top_k=top_k,
        include_metadata=True
    )

    return [
        {
            "page": m.metadata.get("page"),
            "text": m.metadata.get("text", ""),
            "score": round(m.score, 3),
            "source": "Gale Encyclopedia (2002)"
        }
        for m in result.matches
        if m.score >= 0.30
    ]
