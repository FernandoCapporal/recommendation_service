import chromadb
from chromadb.utils import embedding_functions

class RagStore:
    def __init__(self, persist_directory="./chroma_store"):
        self.client = chromadb.PersistentClient(path=persist_directory)
        self.embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
        self.collection = self.client.get_or_create_collection(
            name="events_embeddings",
            embedding_function=self.embedding_fn
        )

    def add_event(self, event_id: str, text: str, metadata: dict):
        """Agrega un evento vectorizado a Chroma."""
        self.collection.add(
            documents=[text],
            metadatas=[metadata],
            ids=[event_id]
        )

    def query(self, query_text: str, top_k: int = 5):
        """Consulta eventos similares."""
        return self.collection.query(query_texts=[query_text], n_results=top_k)
