import weaviate
from urllib.parse import urlparse
from weaviate.classes.config import Configure, Property, DataType
from llama_index.vector_stores.weaviate import WeaviateVectorStore
from .settings import settings

# Singleton client (so we can close it cleanly on shutdown)
_WEAVIATE_CLIENT = None

def _connect_weaviate_v4(url: str):
    parsed = urlparse(url)
    scheme = parsed.scheme or "http"
    host = parsed.hostname or "localhost"
    port = parsed.port or (443 if scheme == "https" else 80)
    return weaviate.connect_to_custom(
        http_host=host,
        http_port=port,
        http_secure=(scheme == "https"),
        grpc_host=host,
        grpc_port=50051,   # adjust if different
        grpc_secure=False,
    )

def get_weaviate_client():
    global _WEAVIATE_CLIENT
    if _WEAVIATE_CLIENT is None:
        _WEAVIATE_CLIENT = _connect_weaviate_v4(settings.WEAVIATE_HTTP)
    return _WEAVIATE_CLIENT

def close_weaviate_client():
    global _WEAVIATE_CLIENT
    if _WEAVIATE_CLIENT is not None:
        try:
            _WEAVIATE_CLIENT.close()
        finally:
            _WEAVIATE_CLIENT = None

def get_vector_store(namespace: str):
    client = get_weaviate_client()

    # Ensure collection exists (v4 returns list[str])
    existing = set(client.collections.list_all())
    if settings.WEAVIATE_CLASS not in existing:
        client.collections.create(
            name=settings.WEAVIATE_CLASS,
            vectorizer_config=Configure.Vectorizer.none(),
            properties=[Property(name="text", data_type=DataType.TEXT)],
        )

    return WeaviateVectorStore(
        weaviate_client=client,
        index_name=settings.WEAVIATE_CLASS,
        text_key="text",
        namespace=namespace,
    )
