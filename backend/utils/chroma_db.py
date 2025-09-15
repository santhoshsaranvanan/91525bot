# backend/utils/chroma_db.py
import os
import chromadb
from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder
from .embeddings import get_embeddings

CHROMA_PATH = "./chroma_store"
COLLECTION_NAME = "pdf_collection"

# Global state
bm25_corpus = []
bm25 = None
reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")


def save_to_chroma(chunks):
    """
    Save text chunks into ChromaDB and BM25 index.
    """
    global bm25, bm25_corpus

    os.makedirs(CHROMA_PATH, exist_ok=True)
    embeddings = get_embeddings(chunks)
    client = chromadb.PersistentClient(path=CHROMA_PATH)

    if COLLECTION_NAME not in [c.name for c in client.list_collections()]:
        collection = client.create_collection(name=COLLECTION_NAME)
    else:
        collection = client.get_collection(COLLECTION_NAME)

    # Add documents with embeddings
    for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
        collection.add(
            documents=[chunk],
            embeddings=[embedding],
            ids=[f"{collection.count()}_{i}"],  # avoid duplicate ids
        )
        bm25_corpus.append(chunk.split())

    # Build BM25 index
    bm25 = BM25Okapi(bm25_corpus)


def rerank_chunks(query, chunks, top_k=5):
    """
    Use MiniLM cross-encoder to rerank chunks based on relevance.
    """
    if not chunks:
        return []

    pairs = [[query, chunk] for chunk in chunks]
    scores = reranker.predict(pairs)
    ranked = sorted(zip(chunks, scores), key=lambda x: x[1], reverse=True)
    return [chunk for chunk, _ in ranked[:top_k]]
    


def search_similar_chunks(query, k=5):
    """
    Hybrid search: semantic (ChromaDB) + keyword (BM25),
    then rerank with MiniLM.
    """
    global bm25

    client = chromadb.PersistentClient(path=CHROMA_PATH)
    collection = client.get_collection(COLLECTION_NAME)

    # --- Semantic search (ChromaDB)
    embedding = get_embeddings([query])[0]
    semantic_results = collection.query(
        query_embeddings=[embedding],
        n_results=k,
    )["documents"][0]
    
    print("semantic------------>",semantic_results)
    print()
    # --- Keyword search (BM25)
    keyword_results = []
    if bm25:
        bm25_scores = bm25.get_scores(query.split())
        top_indices = sorted(
            range(len(bm25_scores)), key=lambda i: bm25_scores[i], reverse=True
        )[:k]
        keyword_results = [" ".join(bm25_corpus[i]) for i in top_indices]
        print("keywordddddd------>",keyword_results)
        print()
    # --- Merge + deduplicate
    combined = list(dict.fromkeys(semantic_results + keyword_results))
    print("combininggggg.....",combined)
    # --- Rerank with MiniLM
    return rerank_chunks(query, combined, top_k=k)
