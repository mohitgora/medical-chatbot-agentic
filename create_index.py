from pinecone import Pinecone, ServerlessSpec
from app.config import settings

pc = Pinecone(api_key=settings.pinecone_api_key)

index_name = "medical-chatbot-v2"

if not pc.has_index(index_name):
    pc.create_index(
        name=index_name,
        dimension=1024,
        vector_type="dense",
        metric="cosine",
        spec=ServerlessSpec(
            cloud="aws",
            region="us-east-1"
        )
    )

print("Index created successfully")